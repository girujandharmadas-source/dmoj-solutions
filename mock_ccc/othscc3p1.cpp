/*
 * Problem: OTHS Coding Competition 3 (Mock CCC) S1 - The 5th Laboratory
 * Problem Code: othscc3p1
 * DMOJ URL: https://dmoj.ca/problem/othscc3p1
 * Language: C++
 */

#include <iostream>
#include <cmath>
#include <algorithm>
#include <iomanip>
#include <limits>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    double x, y, z;
    if (!(std::cin >> x >> y >> z)) {
        return 0;
    }

    int n;
    std::cin >> n;

    double ans = std::numeric_limits<double>::infinity();

    for (int i = 0; i < n; ++i) {
        double xi, yi, zi;
        std::cin >> xi >> yi >> zi;

        double d = std::hypot(x - xi, y - yi);
        double t = 0.0;

        if (zi < z) {
            t = (z - zi) + d / 2.0;
        } else if (zi > z) {
            double glide_t = (zi - z) / 4.0;
            double rem_d = std::max(0.0, d - 3.0 * glide_t);
            t = glide_t + rem_d / 2.0;
        } else {
            t = d / 2.0;
        }

        if (t < ans) {
            ans = t;
        }
    }

    std::cout << std::fixed << std::setprecision(10) << ans << '\n';
    return 0;
}