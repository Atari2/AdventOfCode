#include <algorithm>
#include <charconv>
#include <fstream>
#include <ranges>
#include <string>
#include <string_view>
#include <vector>
#include <cstdio>
#include <unordered_map>
#include <numeric>
#include <print>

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

int to_int(std::string_view view) {
    int value = 0;
    std::from_chars(view.data(), view.data() + view.size(), value);
    return value;
}

int main() {
    auto lines = read_file(SAMPLE_DATA ? "sample_data.txt"sv : "data.txt"sv);
    std::unordered_map<int, int> values{};
    for (const auto& line : lines) {
        auto v = to_int(line);
        values[v]++;
    }
    std::vector<std::pair<int, int>> vs{values.begin(), values.end()};
    std::sort(vs.begin(), vs.end(), [](const auto& lhs, const auto& rhs) { return lhs.second > rhs.second; });
    auto p1 = vs[0].first * vs[1].first * vs[2].first;
    auto p2 = vs[vs.size() - 1].first * vs[vs.size() - 2].first * vs[vs.size() - 3].first;
    std::println("{} {}", p1, p2);
}
