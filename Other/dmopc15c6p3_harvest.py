"""
Problem: DMOPC '15 Contest 6 P3 - Harvest
Problem Code: dmopc15c6p3
DMOJ URL: https://dmoj.ca/problem/dmopc15c6p3
Language: Python 3
"""

import sys
from itertools import accumulate


def main():
    data = iter(map(int, sys.stdin.buffer.read().split()))
    n = next(data)
    q = next(data)
    target = next(data)
    if target == 0:
        print(0)
        return
    diff = [0] * (n + 2)
    diff[1] = q
    for _ in range(q):
        left = next(data)
        right = next(data)
        diff[left] -= 1
        diff[right + 1] += 1
    final_arr = list(accumulate(diff))[1:n + 1]

    left = 0
    current_sum = 0
    best = n + 1

    for right, value in enumerate(final_arr):
        current_sum += value

        while current_sum >= target:
            best = min(best, right - left + 1)
            current_sum -= final_arr[left]
            left += 1

    print(best if best <= n else -1)


if __name__ == "__main__":
    main()
