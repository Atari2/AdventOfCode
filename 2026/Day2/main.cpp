#include <algorithm>
#include <fstream>
#include <ranges>
#include <string>
#include <string_view>
#include <vector>
#include <unordered_map>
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

int main() {
    auto lines = read_file(SAMPLE_DATA ? "sample_data.txt"sv : "data.txt"sv);
    auto pat = "roygbv"sv;
    std::unordered_map<char, std::string_view> choices{
        {'r', "vbgyor"sv },
        {'o', "rvbgyo"sv },
        {'y', "orvbgy"sv },    
        {'g', "yorvbg"sv },
        {'b', "gyorvb"sv },
        {'v', "bgyorv"sv }
    };

    auto calc_dist_p1 = [&](std::string_view line, char waypoint = 'r') -> int {
        int dist = 0;
        for (auto c : line) {
            auto s = pat.find(waypoint);
            auto e = pat.find(c);
            dist += s >= e ? (6 - s + e) : (e - s);
            waypoint = c;
        }
        return dist;
    };

    auto calc_dist_p2 = [&](std::string_view line) -> int {
        std::unordered_map<char, int> counts{};
        for (char c : line) {
            counts[c]++;
        }
        int dist = 0;
        auto current = (pat | v::filter([&line](char c) { return line.contains(c); })).front();
        while (counts.size() > 0) {
            auto w = (choices[current] | v::filter([&counts](char y){ return counts.contains(y); })).front();
            dist += (counts[current] - 1) * 6 + calc_dist_p1(std::string_view{&w, 1}, current);
            counts.erase(current);
            current = w;
        }
        return dist;
    };

    for (const auto& line : lines) {
        std::println("{} {}", calc_dist_p1(line), calc_dist_p2(line));
    }
    
}
