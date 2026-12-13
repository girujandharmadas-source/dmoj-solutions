"""
Problem: CCC '19 S1 - Flipper
Problem Code: ccc19s1
DMOJ URL: https://dmoj.ca/problem/ccc19s1
Language: Python 3
"""

import sys

gridb1 = (0, 0)
gridb2 = (1, 0)
gridb3 = (0, -1)
gridb4 = (1, -1)

grid = {
    gridb1: 1,
    gridb2: 2,
    gridb3: 3,
    gridb4: 4
}


def swap(a, b):
    grid[a], grid[b] = grid[b], grid[a]


def main() -> None:
    lines = list(sys.stdin.read().strip())
    if not lines:
        return
    for letter in lines:
        if letter == "H":
            swap(gridb1, gridb3)
            swap(gridb2, gridb4)
        elif letter == "V":
            swap(gridb1, gridb2)
            swap(gridb3, gridb4)
    print(grid[gridb1], grid[gridb2])
    print(grid[gridb3], grid[gridb4])


if __name__ == "__main__":
    main()
