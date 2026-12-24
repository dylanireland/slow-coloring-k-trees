#!/usr/bin/env python3
"""Checks the finite claims of the paper "Slow coloring of k-trees and of claw-free graphs".

Run it with:  python3 verify.py        (Python 3, no other packages, about ten seconds)

THE GAME.  Two players, Lister and Painter, play on a graph (dots, some of them joined by lines).
In every round Lister marks some of the dots that have no color yet and gets one point for each mark.
Painter then colors some of the marked dots, but no two that are joined by a line. The marks are
erased and the next round begins. The game ends when all dots are colored. s(G) is the number of
points that Lister gets when both play as well as possible.

THE CLAIM UNDER TEST.  A k-tree starts as k dots that are all joined to each other. After that, new
dots are added one at a time, each joined to exactly k old dots that are all joined to each other.
Mahoney, Puleo and West conjectured that for every k-tree T with n dots

        s(star-like k-tree with n dots)  <=  s(T)  <=  s(path-like k-tree with n dots).

This program computes s from the rules, finds k-trees on both wrong sides, and checks the other
numbers in the paper. It uses no theorem about the game. The last line is CONFIRMED if all is well;
otherwise the program stops with an error."""

import json
import os
import sys
import time
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
START = time.time()


def check(condition, message):
    if not condition:
        sys.exit("ERROR: " + message)


# ---------------------------------------------------------------- the value of the game
# A graph is a list "nb": nb[v] is the set of neighbors of dot v, written as a number whose binary
# digit w is 1 if v and w are joined. Sets of dots are written in the same way.

def make(n, edges):
    nb = [0] * n
    for a, b in edges:
        nb[a] |= 1 << b
        nb[b] |= 1 << a
    return nb


def edges_of(nb):
    return [(a, b) for b in range(len(nb)) for a in range(b) if nb[a] >> b & 1]


def independent_sets(nb):
    """free[S] is True if no two dots of S are joined."""
    free = [True] * (1 << len(nb))
    for S in range(1, len(free)):
        v = S.bit_length() - 1
        rest = S ^ (1 << v)
        free[S] = free[rest] and not nb[v] & rest
    return free


def s(nb):
    """The value of the game. value[U] is the number of points still to come if exactly the dots of U
    are uncolored. For every U we try every nonempty set M that Lister can mark. Painter answers with
    the best nonempty set I inside M without a line. (Coloring nothing never helps Painter: the
    position stays the same and Lister has got points.)  reply[M] is the smallest value[U minus I]
    over all these I. It is found from smaller M: either I = M, or I lacks some dot of M."""
    size = 1 << len(nb)
    free = independent_sets(nb)
    ones = [bin(S).count("1") for S in range(size)]
    value = [0] * size
    reply = [10 ** 6] * size            # reply[0] stays huge: Painter must color something
    for U in range(1, size):
        best = 0
        M = 0
        while True:
            M = (M - U) & U             # the next subset of U, in increasing order
            if M == 0:
                break
            r = value[U ^ M] if free[M] else 10 ** 6
            x = M
            while x:
                low = x & -x
                if reply[M ^ low] < r:
                    r = reply[M ^ low]
                x ^= low
            reply[M] = r
            if ones[M] + r > best:
                best = ones[M] + r
        value[U] = best
    return value[-1]


def chromatic_sum(nb):
    """The least sum of the numbers in a proper coloring with the numbers 1, 2, 3, ..."""
    size = 1 << len(nb)
    free = independent_sets(nb)
    best = [0] * size
    for U in range(1, size):
        I = U
        least = 10 ** 6
        while I:
            if free[I] and best[U ^ I] < least:
                least = best[U ^ I]
            I = (I - 1) & U
        best[U] = least + bin(U).count("1")
    return best[-1]


# ---------------------------------------------------------------- the graphs of the paper
def t(m):
    """triangular number 1 + 2 + ... + m"""
    return m * (m + 1) // 2


def u(x):
    """the largest m with t(m) <= x (tau(x) in the paper)"""
    m = 0
    while t(m + 1) <= x:
        m += 1
    return m


def star_like(k, n):
    """k centers, joined to each other and to all other dots; the other dots are not joined"""
    return make(n, [(a, b) for b in range(n) for a in range(min(b, k))])


def path_like(k, n):
    """dots 0, 1, ..., n-1; two dots are joined if their numbers differ by at most k"""
    return make(n, [(a, b) for b in range(n) for a in range(max(0, b - k), b)])


def modified_star(k, u_):
    """the k-tree L(k,u): star-like graph with t(u)-1 leaves, and one more dot joined to only k-1 of
    the centers and to one leaf"""
    r = t(u_)
    nb = star_like(k, k + r - 1)
    return add_dot(nb, list(range(k - 1)) + [k])


def add_dot(nb, neighbors):
    new = nb + [0]
    for a in neighbors:
        new[a] |= 1 << len(nb)
        new[-1] |= 1 << a
    return new


def is_clique(nb, dots):
    return all(nb[a] >> b & 1 for a, b in combinations(dots, 2))


def is_k_tree(nb, k):
    """Takes dots away in the reverse order: a dot may go if it has exactly k neighbors and these are
    joined to each other. The graph is a k-tree if k dots, all joined, are left at the end."""
    left = set(range(len(nb)))
    while len(left) > k:
        for v in left:
            around = [w for w in left if nb[v] >> w & 1]
            if len(around) == k and is_clique(nb, around):
                left.remove(v)
                break
        else:
            return False
    return is_clique(nb, sorted(left))


def next_k_trees(nb, k):
    """all k-trees with one more dot"""
    return [add_dot(nb, Q) for Q in combinations(range(len(nb)), k) if is_clique(nb, Q)]


def contains_union(k, sizes):
    """The k-tree of Lemma 5.1: it contains, side by side, a complete graph on k+1 dots for every 1 in
    'sizes' and a star-like graph with 3 leaves for every 3. Every new dot is checked to be joined to
    k old dots that are all joined to each other."""
    nb = None
    for leaves in sizes:
        if nb is None:
            nb = star_like(k, k)
            centers = list(range(k))
        else:
            old = centers               # k dots of the previous piece, all joined to each other
            centers = []
            for i in range(k):
                Q = old[i:] + centers
                check(len(Q) == k and is_clique(nb, Q), "a step of the gluing is not allowed")
                nb = add_dot(nb, Q)
                centers.append(len(nb) - 1)
        for _ in range(leaves):
            check(is_clique(nb, centers), "a step of the gluing is not allowed")
            nb = add_dot(nb, centers)
    return nb


# ---------------------------------------------------------------- are two graphs the same?
def fingerprint(nb):
    """numbers for the dots that do not depend on their order"""
    n = len(nb)
    c = [bin(x).count("1") for x in nb]
    for _ in range(3):
        c = [hash((c[v], tuple(sorted(c[w] for w in range(n) if nb[v] >> w & 1)))) for v in range(n)]
    return c


def same_graph(a, b):
    """True if the dots of a can be matched with the dots of b so that lines go to lines"""
    n = len(a)
    ca, cb = fingerprint(a), fingerprint(b)
    if sorted(ca) != sorted(cb):
        return False

    def place(v, image):
        if v == n:
            return True
        for w in range(n):
            if w not in image and ca[v] == cb[w] and \
                    all((a[v] >> x & 1) == (b[w] >> image[x] & 1) for x in range(v)):
                if place(v + 1, image + [w]):
                    return True
        return False
    return place(0, [])


# ================================================================ the checks
def part_1():
    print("1. The smallest case, n = k+3 (Theorem 1.2).")
    for k in range(1, 7):
        trees = [star_like(k, k)]
        for _ in range(3):
            trees = [x for y in trees for x in next_k_trees(y, k)]
        A, B = star_like(k, k + 3), path_like(k, k + 3)
        for x in trees:
            check(same_graph(x, A) or same_graph(x, B), "a third k-tree on k+3 dots")
        check(not same_graph(A, B), "the two k-trees are the same")
        a, b = s(A), s(B)
        check(a == t(k + 2) and b == t(k + 1) + 3 and a - b == k - 1, "wrong value for k = %d" % k)
        print("   k = %d: only 2 different k-trees on %d dots; star-like %d, path-like %d%s"
              % (k, k + 3, a, b, "" if k > 1 else "   (k = 1 is no counterexample)"))


def part_2():
    print("2. The upper bound fails (Theorem 1.3).")
    for k, sizes, single in ((2, [3], 0), (2, [1, 3], 0), (2, [3, 3], 0), (2, [1, 1, 3], 0), (3, [1, 3], 0),
                             (4, [3], 0), (5, [3], 1)):
        T = contains_union(k, sizes)
        if single:                      # one more dot, joined to k dots of the last piece
            T = next_k_trees(T, k)[-1]
        n = len(T)
        check(is_k_tree(T, k), "not a k-tree")
        check(n % (k + 1) != 0, "n is a multiple of k+1")
        a, b = s(T), s(path_like(k, n))
        check(2 * (a - single) >= (k + 2) * (n - single), "value smaller than the proof says")
        check(a > b, "no counterexample to the upper bound")
        print("   k = %d, n = %2d: a k-tree with value %d, path-like k-tree %d" % (k, n, a, b))


def part_3():
    print("3. The lower bound fails (Theorem 1.4).")
    for k, uu in ((2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (4, 2), (4, 3), (5, 2), (5, 3), (6, 2)):
        L = modified_star(k, uu)
        n = len(L)
        check(n == k + t(uu) and is_k_tree(L, k), "not a k-tree")
        a, b = s(L), s(star_like(k, n))
        check(b == t(k + uu) and a == b - (k - 1), "wrong value")
        print("   k = %d, n = %2d: L(%d,%d) has value %d, star-like k-tree %d" % (k, n, k, uu, a, b))


def part_4():
    print("4. All small k-trees (Table 1).")
    table = json.load(open(os.path.join(HERE, "table.json")))["rows"]
    trees = json.load(open(os.path.join(HERE, "ktrees.json")))["graphs"]
    for row in table:                   # the two formulas, for all rows
        k, n = row["k"], row["n"]
        r = n - k
        check(row["star_like"] == r + t(k) + k * u(r), "star-like entry")
        check(row["path_like"] == n // (k + 1) * t(k + 1) + t(n % (k + 1)), "path-like entry")
        check(row["smallest"] <= min(row["star_like"], row["path_like"]), "smallest entry")
        check(row["largest"] >= max(row["star_like"], row["path_like"]), "largest entry")
        check(2 * row["largest"] <= (k + 2) * n, "the bound in the question fails")
    for row in table:                   # the rows whose graphs are listed in ktrees.json, from the rules
        k, n = row["k"], row["n"]
        if "%d,%d" % (k, n) not in trees:
            continue
        here = [make(n, e) for e in trees["%d,%d" % (k, n)]]
        group = {}                      # graphs with the same fingerprint
        for x in here:
            check(is_k_tree(x, k), "not a k-tree")
            same = group.setdefault(tuple(sorted(fingerprint(x))), [])
            check(not any(same_graph(x, y) for y in same), "a graph is listed twice")
            same.append(x)
        # Nothing is missing: every k-tree with one dot less, grown in every possible way, is in the list.
        before = [make(n - 1, e) for e in trees.get("%d,%d" % (k, n - 1), [])] or [star_like(k, k + 2)]
        for x in before:
            for y in next_k_trees(x, k):
                same = group.get(tuple(sorted(fingerprint(y))), [])
                check(any(same_graph(y, z) for z in same), "a k-tree is missing in the list")
        values = [s(x) for x in here]
        check([len(here), min(values), max(values)] == [row["number"], row["smallest"], row["largest"]], "table row")
        check(s(star_like(k, n)) == row["star_like"] and s(path_like(k, n)) == row["path_like"], "table row")
        print("   k = %d, n = %2d: %3d k-trees, values %d to %d, star-like %d, path-like %d"
              % (k, n, len(here), min(values), max(values), row["star_like"], row["path_like"]))
    print("   the other rows of the table: only the two formulas and the order of the numbers were checked")


def part_5():
    print("5. Graphs without claws (Theorem 1.5) and powers of paths.")

    def has_claw(nb):
        n = len(nb)
        return any(not (nb[a] >> b & 1 or nb[a] >> c & 1 or nb[b] >> c & 1)
                   for v in range(n) for a, b, c in combinations([w for w in range(n) if nb[v] >> w & 1], 3))
    graphs = [[0]]
    counts = []
    for n in range(1, 7):
        if n > 1:                       # join a new dot to any set of old dots; keep one copy of each graph
            new = {}
            for g in graphs:
                for S in range(1 << (n - 1)):
                    x = add_dot(g, [a for a in range(n - 1) if S >> a & 1])
                    group = new.setdefault(tuple(sorted(fingerprint(x))), [])
                    if not any(same_graph(x, y) for y in group):
                        group.append(x)
            graphs = [x for group in new.values() for x in group]
        good = [g for g in graphs if not has_claw(g)]
        for g in good:
            check(s(g) == chromatic_sum(g), "s differs from the chromatic sum")
        counts.append("%d of %d" % (len(good), len(graphs)))
    print("   s = chromatic sum for all graphs without claws; dots 1 to 6: " + ", ".join(counts) + " graphs")
    claw = star_like(1, 4)
    check(has_claw(claw) and s(claw) == 6 and chromatic_sum(claw) == 5, "the claw")
    print("   (on the claw itself, the star with 3 leaves, they differ: 6 and 5)")
    for k in range(1, 6):
        for n in range(1, 10):
            check(s(path_like(k, n)) == n // (k + 1) * t(k + 1) + t(n % (k + 1)), "power of a path")
    print("   the formula for path-like graphs holds for k = 1 to 5 and n = 1 to 9")

    def rook(rows):                     # squares of a board with rows of the given lengths
        cells = [(i, j) for i, m in enumerate(rows) for j in range(m)]
        return make(len(cells), [(a, b) for b in range(len(cells)) for a in range(b)
                                 if cells[a][0] == cells[b][0] or cells[a][1] == cells[b][1]])
    for rows, want in (((3, 3, 3), 18), ((4, 4), 20), ((5, 5), 30), ((4, 3, 2), None), ((4, 2, 1, 1), None)):
        g = rook(rows)
        a = s(g)
        check(a == chromatic_sum(g) and (want is None or a == want), "rook graph")
    print("   boards for a rook: s = chromatic sum for the shapes 333 (18), 44 (20), 55 (30), 432, 4211")


for part in (part_1, part_2, part_3, part_4, part_5):
    part()
print("%.0f seconds" % (time.time() - START))
print("CONFIRMED")
