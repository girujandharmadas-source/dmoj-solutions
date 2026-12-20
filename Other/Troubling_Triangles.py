"""
Problem: Troubling Triangles
Problem Code: geometry1
DMOJ URL: https://dmoj.ca/problem/geometry1
Language: Python 3
"""

import sys
import math


def main() -> None:
    def dist(p1, p2):
        return math.sqrt(
            (p2[0] - p1[0]) ** 2 +
            (p2[1] - p1[1]) ** 2 +
            (p2[2] - p1[2]) ** 2
        )

    def triangle_area_3d(x, y, z):
        a = dist(x, y)
        b = dist(y, z)
        c = dist(z, x)

        s = (a + b + c) / 2
        area = math.sqrt(max(0.0, s * (s - a) * (s - b) * (s - c)))
        perimeter = a + b + c
        return area, perimeter

    lines = list(map(int, sys.stdin.read().split()))
    if not lines:
        return
    n = lines[0]
    for i in range(1, 1 + 6 * n, 6):
        x = [lines[i], lines[i + 1], 0]
        y = [lines[i + 2], lines[i + 3], 0]
        z = [lines[i + 4], lines[i + 5], 0]
        area, perimeter = triangle_area_3d(x, y, z)
        print(f"{area:.2f} {perimeter:.2f}")


if __name__ == "__main__":
    main()
