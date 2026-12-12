"""
Problem: CCC '11 S2 - Multiple Choice
Problem Code: ccc11s2
DMOJ URL: https://dmoj.ca/problem/ccc11s2
Language: Python 3
"""

import sys


def main() -> None:
    lines = sys.stdin.read().split()
    if not lines:
        return

    n = int(lines[0])

    answers = [answer.upper() for answer in lines[1:n + 1]]
    correct = [key.upper() for key in lines[n + 1:n * 2 + 1]]

    print(sum(student == key for student, key in zip(answers, correct)))


if __name__ == "__main__":
    main()
