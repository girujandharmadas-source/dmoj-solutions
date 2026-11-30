"""
Problem: CCC '18 J3 - Are we there yet?
Problem Code: ccc18j3
DMOJ URL: https://dmoj.ca/problem/ccc18j3
Language: Python 3
"""

a, b, c, d = map(int, input().split())
dbc1and1 = a - a
dbc1and2 = a
dbc1and3 = a + b
dbc1and4 = a + b + c
dbc1and5 = a + b + c + d
print(dbc1and1, dbc1and2, dbc1and3, dbc1and4, dbc1and5)
print(dbc1and2, dbc1and2 - dbc1and2, dbc1and3 - dbc1and2, dbc1and4 - dbc1and2, dbc1and5 - dbc1and2)
print(dbc1and3, dbc1and3 - dbc1and2, dbc1and3 - dbc1and3, dbc1and4 - dbc1and3, dbc1and5 - dbc1and3)
print(dbc1and4, dbc1and4 - dbc1and2, dbc1and4 - dbc1and3, dbc1and4 - dbc1and4, dbc1and5 - dbc1and4)
print(dbc1and5, dbc1and5 - dbc1and2, dbc1and5 - dbc1and3, dbc1and5 - dbc1and4, dbc1and5 - dbc1and5)
