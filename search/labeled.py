"""Reads the output of nauty's  countg --a  (numbers of graphs by the size of the automorphism group) and compares the sum of
n!/|Aut| with the number of labeled k-trees, C(n,k) (k(n-k)+1)^(n-k-2) (Beineke and Pippert).   python3 labeled.py k n < in"""
import math
import re
import sys

k, n = int(sys.argv[1]), int(sys.argv[2])
total = sum(int(c) * math.factorial(n) // int(a) for c, a in re.findall(r"(\d+) graphs? : groupsize=(\d+)", sys.stdin.read()))
print("   labeled k-trees: %d, %s" % (total, "complete" if total == math.comb(n, k) * (k * (n - k) + 1) ** (n - k - 2) else "NOT COMPLETE"))
