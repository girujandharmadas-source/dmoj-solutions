"""
Problem: CCC '10 J5 - Knight Hop
Problem Code: ccc10j5
DMOJ URL: https://dmoj.ca/problem/ccc10j5
Language: Python 3
"""

import sys
from collections import deque

def min_knight_moves(start_x, start_y, end_x, end_y):
    dx = [-2, -2, -1, -1,  1,  1,  2,  2]
    dy = [-1,  1, -2,  2, -2,  2, -1,  1]

    queue = deque([(start_x, start_y, 0)])
    visited = {(start_x, start_y)}

    while queue:
        x, y, moves = queue.popleft()

        if x == end_x and y == end_y:
            return moves

        for i in range(8):
            nx = x + dx[i]
            ny = y + dy[i]

            if 1 <= nx <= 8 and 1 <= ny <= 8 and (nx, ny) not in visited:
                visited.add((nx, ny))
                queue.append((nx, ny, moves + 1))

tokens = sys.stdin.read().split()
start_x, start_y, end_x, end_y = map(int, tokens)

print(min_knight_moves(start_x, start_y, end_x, end_y))
