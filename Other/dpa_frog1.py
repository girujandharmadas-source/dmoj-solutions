"""
Problem: Educational DP Contest AtCoder A - Frog 1
Problem Code: dpa
DMOJ URL: https://dmoj.ca/problem/dpa
Language: Python 3
"""

import sys


def frog1(heights: list[int]) -> int:
    n = len(heights)
    if n == 1:
        return 0

    dp0 = 0
    dp1 = abs(heights[1] - heights[0])

    for i in range(2, n):
        current = min(
            dp1 + abs(heights[i] - heights[i - 1]),
            dp0 + abs(heights[i] - heights[i - 2]),
        )
        dp0, dp1 = dp1, current

    return dp1


def main() -> None:
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return

    n = data[0]
    heights = data[1:1 + n]
    print(frog1(heights))


if __name__ == "__main__":
    main()
