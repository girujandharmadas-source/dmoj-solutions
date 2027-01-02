"""
Problem: CCC '25 J4 - Sunny Days
Problem Code: ccc25j4
DMOJ URL: https://dmoj.ca/problem/ccc25j4
Language: Python 3
"""

import sys

input = sys.stdin.readline
ndays = int(input())
items = [input().strip() for _ in range(ndays)]  
def sunshine(items):  
    if 'P' not in items:
        return len(items) - 1

    left = 0
    p_count = 0
    max_len = 0

    for right in range(len(items)):
        if items[right] == 'P':
            p_count += 1

        while p_count > 1:
            if items[left] == 'P':
                p_count -= 1
            left += 1

        max_len = max(max_len, right - left + 1)

    return max_len

print(sunshine(items))
