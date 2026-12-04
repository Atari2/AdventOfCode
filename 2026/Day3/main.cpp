#include <algorithm>
#include <fstream>
#include <ranges>
#include <string>
#include <string_view>
#include <vector>
#include <unordered_map>
#include <numeric>
#include <print>
#include <cmath>
#include <generator>
#include <tuple>
#include <thread>

namespace r = std::ranges;
namespace v = std::ranges::views;
using namespace std::string_view_literals;

constexpr bool SAMPLE_DATA = true;

std::vector<std::string> read_file(std::string_view filename) {
    std::ifstream file(filename.data());
    std::vector<std::string> lines;
    std::string line;
    while (std::getline(file, line)) {
        lines.push_back(line);
    }
    return lines;
}

using pi = std::pair<int, int>;
using dp = std::pair<pi, float>;
using tp = std::array<dp, 3>;

std::generator<tp> combinations(const std::vector<std::pair<pi, float>>& pool) {
    int n = pool.size();
    constexpr size_t r = 3;
    if (r > n) {
        co_return ;
    }
    std::array<int, 3> indices{0, 1, 2};
    co_yield tp{pool[0], pool[1], pool[2]};
    while (true) {
        bool finished = true;
        int i = r - 1;
        for (; i >= 0; i--) {
            if (indices[i] != i + n - r) {
                finished = false;
                break;
            }
        }
        if (finished) co_return;
        indices[i] += 1;
        for (int j = i + 1; j < r; j++) {
            indices[j] = indices[j - 1] + 1;
        }
        co_yield tp{pool[indices[0]], pool[indices[1]], pool[indices[2]]};
    }

}

bool isclose(float a, float b) {
    constexpr auto rtol = 1e-05;
    constexpr auto atol = 1e-08;
    return std::abs(a - b) <= (atol + rtol * std::abs(b));
}
const float cn = M_SQRT2;
float norm(pi p1, pi p2) {
    pi dist{std::abs(p1.first - p2.first), std::abs(p1.second - p2.second)};
    return std::sqrt(float(dist.first * dist.first) + float(dist.second * dist.second));
}
bool check_patt(pi a, pi b, pi c, float d1, float d2, float d3) {
    if (isclose(d1, d2) && isclose(d3, d1*cn)) {
        auto dist_ab = norm(a, c);
        auto dist_bc = norm(b, c);
        return isclose(dist_ab, d1) && isclose(dist_bc, d2);
    }
    return false;
}



auto find_squares(const std::vector<std::string>& matrix) {
    std::atomic_size_t sq = 0;
    std::vector<std::pair<int, int>> positions{};
    for (const auto& [i, v] : matrix | v::enumerate) {
        for (auto [j, c] : v | v::enumerate) {
            if (c == '#') {
                positions.emplace_back(i, j);
            }
        }
    }

    for (const auto& [i, p] : positions | v::enumerate) {
        std::vector<std::pair<pi, float>> distances{};
        for (const auto& o : positions) {
            if (o != p) {
                distances.emplace_back(o, norm(o, p));
            }
        }
        for (auto comb : combinations(distances)) {
            std::sort(comb.begin(), comb.end(), [](const auto& lhs, const auto& rhs) {
                return lhs.second < rhs.second;
            });
            const auto& [ad1, bd2, cd3] = comb;
            const auto& [a, d1] = ad1;
            const auto& [b, d2] = bd2;
            const auto& [c, d3] = cd3;
            if (check_patt(a, b, c, d1, d2, d3)) {
                sq += 1;
            }
        }
    }
    return sq / 4;
}

int main() {
    auto lines = read_file(SAMPLE_DATA ? "sample_data.txt"sv : "data.txt"sv);
    std::println("{}", find_squares(lines));
}
