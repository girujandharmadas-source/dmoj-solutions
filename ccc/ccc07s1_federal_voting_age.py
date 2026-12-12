"""
Problem: CCC '07 S1 - Federal Voting Age
Problem Code: ccc07s1
DMOJ URL: https://dmoj.ca/problem/ccc07s1
Language: Python 3
"""

import sys


def main() -> None:
    lines = list(map(int, sys.stdin.read().split()))
    if not lines:
        return
    n = int(lines[0])
    age = [float((2007 - (num[0])) + (2 - num[1])/12 + (27 - num[2])/365.2425) for num in (lines[i:i + 3] for i in range(1, 3 * n + 1, 3))]

    for a in age:
        if a >= 18:
            print("Yes")
        else:
            print("No")


if __name__ == "__main__":
    main()
