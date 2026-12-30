"""
Problem: CCC '08 S2 - Pennies in the Ring
Problem Code: ccc08s2
DMOJ URL: https://dmoj.ca/problem/ccc08s2
Language: Python 3
"""

import math
import sys


def count_quarter_sum(r: int) -> int:
    r2 = r * r
    k = math.isqrt(r2 // 2)
    s = 0
    for x in range(1, k + 1):
        s += math.isqrt(r2 - x * x)
    return 2 * s - k * k


def solve() -> None:
    tokens = sys.stdin.read().split()
    out = []
    for token in tokens:
        r = int(token)
        if r == 0:
            break
        quarter_sum = count_quarter_sum(r)
        total_lattice_points = 1 + 4 * r + 4 * quarter_sum
        out.append(str(total_lattice_points))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    solve()
