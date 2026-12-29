"""
Problem: CCC '21 S3 - Lunch Concert
Problem Code: ccc21s3
DMOJ URL: https://dmoj.ca/problem/ccc21s3
Language: Python 3
"""

import sys

input = sys.stdin.readline

n = int(input())
friends = [tuple(map(int, input().split())) for _ in range(n)]

def total_time(c):
    total = 0
    for p, w, d in friends:
        dist = abs(c - p) - d
        if dist > 0:
            total += w * dist
    return total


lo = min(p for p, w, d in friends)
hi = max(p for p, w, d in friends)

while lo < hi:
    mid = (lo + hi) // 2
    if total_time(mid) > total_time(mid + 1):
        lo = mid + 1
    else:
        hi = mid

print(total_time(lo))
