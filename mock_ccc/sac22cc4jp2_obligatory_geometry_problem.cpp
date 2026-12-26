/*
 * Problem: SAC '22 Code Challenge 4 Junior P2 - Obligatory Geometry Problem
 * Problem Code: sac22cc4jp2
 * DMOJ URL: https://dmoj.ca/problem/sac22cc4jp2
 * Language: C++
 */

#include <iostream>
#include <string>
#include <vector>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int n, q;
    if (!(std::cin >> n >> q)) {
        return 0;
    }

    std::vector<std::string> polygons(n, "rhombus");

    for (int i = 0; i < q; ++i) {
        std::string operation, shape;
        int index;
        std::cin >> operation >> shape >> index;

        if (operation == "set") {
            polygons[index - 1] = shape;
        } else {
            std::cout << (polygons[index - 1] == shape ? 1 : 0) << '\n';
        }
    }

    return 0;
}
