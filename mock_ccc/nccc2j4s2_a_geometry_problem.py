"""
Problem: Mock CCC '18 Contest 2 J4/S2 - A Geometry Problem
Problem Code: nccc2j4s2
DMOJ URL: https://dmoj.ca/problem/nccc2j4s2
Language: Python 3
"""

import math

rects = []
area = 0

for _ in range(3):
    w, h = map(int, input().split())
    if w < h:
        w, h = h, w
    rects.append((w, h))
    area += w * h

S = math.isqrt(area)
rects.sort(reverse=True)

if S * S != area or rects[0][0] != S:
    print("NO")
else:
    rem_w = S
    rem_h = S - rects[0][1]

    if (rem_w in rects[1] and rem_w in rects[2]) or (rem_h in rects[1] and rem_h in rects[2]):
        print("YES")
    else:
        print("NO")
