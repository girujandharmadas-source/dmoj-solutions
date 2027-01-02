"""
Problem: CCC '25 J3 - Product Codes
Problem Code: ccc25j3
DMOJ URL: https://dmoj.ca/problem/ccc25j3
Language: Python 3
"""

import re


n = int(input())

for _ in range(n):
    product_code = input().strip()

    uppercase_letters = "".join(re.findall(r"[A-Z]", product_code))
    numbers = re.findall(r"[+-]?\d+", product_code)
    total = sum(int(number) for number in numbers)

    print(f"{uppercase_letters}{total}")
