"""
Problem: SAC '22 Code Challenge 4 Junior P2 - Obligatory Geometry Problem
Problem Code: sac22cc4jp2
DMOJ URL: https://dmoj.ca/problem/sac22cc4jp2
Language: Python 3
"""

import sys

def main() -> None:
    lines = sys.stdin.read().split()
    if not lines:
        return

    n = int(lines[0])
    q = int(lines[1])
    polygons = ["rhombus"] * n

    index = 2
    for _ in range(q):
        operation = lines[index]
        shape = lines[index + 1]
        polygon_index = int(lines[index + 2]) - 1
        index += 3

        if operation == "set":
            polygons[polygon_index] = shape
        else:
            print(1 if polygons[polygon_index] == shape else 0)


if __name__ == "__main__":
    main()

    