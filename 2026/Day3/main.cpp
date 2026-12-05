#include <algorithm>
#include <fstream>
#include <ranges>
#include <string>
#include <string_view>
#include <vector>
#include <numeric>
#include <print>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <generator>

namespace r = std::ranges;
namespace v = std::ranges::views;
using namespace std::string_view_literals;

constexpr bool SAMPLE_DATA = false;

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

std::generator<std::pair<pi, pi>> combinations(const std::vector<pi>& pool) {
    int n = pool.size();
    constexpr size_t r = 2;
    if (r > n) {
        co_return ;
    }
    std::array<int, 2> indices{0, 1};
    co_yield {pool[0], pool[1]};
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
        co_yield {pool[indices[0]], pool[indices[1]]};
    }

}

auto ds(std::pair<int, int> p1, std::pair<int, int> p2) {
    auto d1 = p1.first - p2.first;
    auto d2 = p1.second - p2.second;
    return d1*d1 +  d2*d2;
}

namespace std {
    template <>
    struct hash<pi> {
        constexpr size_t operator()(const pi& p) const noexcept {
            return ((size_t)p.first << 32) | p.second;
        }
    };

}

auto find_squares(const std::vector<std::string>& matrix) {
    std::size_t sq = 0;
    std::unordered_set<pi> positions{};
    for (const auto& [i, v] : matrix | v::enumerate) {
        for (auto [j, c] : v | v::enumerate) {
            if (c == '#') {
                positions.insert(pi{static_cast<int>(i), static_cast<int>(j)});
            }
        }
    }
    
    for (const auto& p : positions) {
        std::unordered_map<int, std::vector<pi>> by_dist{};
        for (const auto& o : positions) {
            if (o != p) {
                by_dist[ds(o, p)].push_back(o);
            }
        }
        for (const auto& [d2, same] : by_dist) {
            for (const auto& [a, b] : combinations(same)) {
                if (ds(a, b) == 2*d2) {
                    pi v{a.first + b.first - p.first, a.second + b.second - p.second};
                    if (positions.contains(v)) {
                        sq ++;
                    }
                }
            }
        }
    }

    return sq / 4;
}

auto find_with_delta(const std::vector<std::string>& matrix, size_t i, size_t j) {
    auto delta = 1;
    auto squares = 0;
    while (true) {
        try {
            auto h = matrix.at(i + delta).at(j);
            auto v = matrix.at(i).at(j + delta);
            auto d = matrix.at(i + delta).at(j + delta);
            if (h == '#' && v == '#' && d == '#') {
                squares ++;
            }
        } catch (const std::out_of_range&) {
            break;
        }
        delta += 1;
    }
    return squares;
}

auto p1(const std::vector<std::string>& data) {
    int squares = 0;
    for (const auto& [i, row] : data | v::enumerate) {
        for (const auto& [j, cell] : row | v::enumerate) {
            if (cell == '#') {
                squares += find_with_delta(data, i, j);
            }
        }
    }
    return squares;
}

int main() {
    auto lines = read_file(SAMPLE_DATA ? "sample_data.txt"sv : "data.txt"sv);
    std::println("{} {}", p1(lines), find_squares(lines));
}
