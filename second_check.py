#!/usr/bin/env python3
"""A second check of the paper "Slow coloring of k-trees and of claw-free graphs", by other methods
than verify.py and without any code from it.   Run:  python3 second_check.py   (about ten seconds)

A. The value of the game by a search from the top, on sets of vertices. Lister marks only connected
   sets, Painter colors only independent sets that cannot be enlarged (Observation 1.2 of Mahoney,
   Puleo and West says that this is enough).
B. The graphs of Theorem 1.4 for much larger n. Vertices that play the same part are only counted.
C. Painter's strategy in the proof of Theorem 1.4, played against every answer of Lister.
D. Painter's strategy in the proof of Theorem 1.5, on all small claw-free graphs and in whole games on
   larger ones.
E. The lists of k-trees are complete: a count of labeled k-trees against the formula of Beineke and
   Pippert, C(n,k) (k(n-k)+1)^(n-k-2)."""

import json
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

sys.setrecursionlimit(10 ** 6)


def need(ok, what):
    if not ok:
        raise SystemExit("ERROR in " + what)


def T(m):
    return sum(range(m + 1))


def U(x):
    return max(m for m in range(x + 2) if T(m) <= x)


class Graph:
    def __init__(self, vertices, edges):
        self.around = {v: set() for v in vertices}
        for a, b in edges:
            self.around[a].add(b)
            self.around[b].add(a)

    # ------------------------------------------------------------ A
    def connected_sets(self, inside):
        """every connected set of vertices once: grow from the smallest vertex"""
        order = sorted(inside)
        for i, root in enumerate(order):
            allowed = set(order[i:])
            stack = [(frozenset([root]), self.around[root] & allowed, frozenset([root]))]
            while stack:
                have, border, seen = stack.pop()
                yield have
                border = sorted(border - seen)
                for j, v in enumerate(border):
                    now_seen = seen | set(border[:j + 1])
                    stack.append((have | {v}, (set(border) | (self.around[v] & allowed)) - now_seen, now_seen))

    def maximal_independent(self, marked):
        """independent subsets of 'marked' that cannot be enlarged inside 'marked'"""
        def rec(chosen, open_, closed):
            if not open_:
                if not closed:
                    yield chosen
                return
            pivot = min(open_ | closed, key=lambda v: len(open_ & (self.around[v] | {v})))
            for v in sorted(open_ & (self.around[pivot] | {pivot})):
                away = self.around[v] | {v}
                yield from rec(chosen | {v}, open_ - away, closed - away)
                open_ = open_ - {v}
                closed = closed | {v}
        yield from rec(frozenset(), frozenset(marked), frozenset())

    def value(self):
        @lru_cache(maxsize=None)
        def val(left):
            if not left:
                return 0
            return max(len(M) + min(val(left - I) for I in self.maximal_independent(M))
                       for M in self.connected_sets(left))
        return val(frozenset(self.around))

    def automorphisms(self):
        vs = sorted(self.around, key=lambda v: len(self.around[v]))
        deg = {v: len(self.around[v]) for v in vs}

        def count(i, image):
            if i == len(vs):
                return 1
            total = 0
            for w in vs:
                if deg[w] == deg[vs[i]] and w not in image.values() and \
                        all((x in self.around[vs[i]]) == (image[x] in self.around[w]) for x in vs[:i]):
                    image[vs[i]] = w
                    total += count(i + 1, image)
                    del image[vs[i]]
            return total
        return count(0, {})


def star_like(k, r):
    names = ["c%d" % i for i in range(k)] + ["x%d" % i for i in range(r)]
    return Graph(names, [(a, b) for i, b in enumerate(names) for a in names[:min(i, k)]])


def path_like(k, n):
    return Graph(range(n), [(i, i + d) for i in range(n) for d in range(1, k + 1) if i + d < n])


def ell(k, u):
    r = T(u)
    names = ["c%d" % i for i in range(k)] + ["x%d" % i for i in range(r - 1)]
    e = [(a, b) for i, b in enumerate(names) for a in names[:min(i, k)]]
    return Graph(names + ["w"], e + [("w", "c%d" % i) for i in range(1, k)] + [("w", "x0")])


def part_A():
    for k in range(1, 6):
        need(star_like(k, 3).value() == T(k + 2), "A star-like")
        need(path_like(k, k + 3).value() == T(k + 1) + 3, "A path-like")
    for k, u in ((2, 2), (3, 2), (4, 2), (5, 2), (2, 3), (3, 3)):
        need(ell(k, u).value() == T(k + u) - (k - 1), "A L(k,u)")
    here = Path(__file__).resolve().parent
    lists = json.loads((here / "ktrees.json").read_text())["graphs"]
    rows = {(r["k"], r["n"]): r for r in json.loads((here / "table.json").read_text())["rows"]}
    done = 0
    for name, graphs in lists.items():
        k, n = map(int, name.split(","))
        if n > 8:
            continue
        v = [Graph(range(n), e).value() for e in graphs]
        need((min(v), max(v), len(v)) == (rows[k, n]["smallest"], rows[k, n]["largest"], rows[k, n]["number"]), "A table")
        done += len(v)
    random.seed(1)
    for _ in range(60):                 # Lemma 2.1 on random graphs
        n = random.randint(1, 6)
        p = random.random()
        e = [(a, b) for b in range(n) for a in range(b) if random.random() < p]
        s = Graph(range(n), e).value()
        need(Graph(range(n + 1), e + [(a, n) for a in range(n)]).value() <= s + 1 + U(s), "A Lemma 2.1")
    print("A. search from the top: the values for n = k+3 (k = 1 to 5), L(k,u) up to 9 vertices, %d k-trees of the"
          " table with at most 8 vertices" % done)


# ---------------------------------------------------------------- B and C
# A position is (j, c, l, w, a): j vertices that are joined to everything, then the vertices c, l, w (0 or 1
# each) and a further leaves. Lines: c-l, c-leaves, l-w. The k-tree L(k,u) is (k-1, 1, 1, 1, T(u)-2).

def answers(pos, mark):
    """the positions that Painter can reach, with the kind of answer"""
    j, c, l, w, a = pos
    mj, mc, ml, mw, ma = mark
    if mj:
        yield "center", (j - 1, c, l, w, a)
    if mc:
        yield "c", (j, 0, l, w - mw, a)
    if ml:
        yield "l", (j, c, 0, w, a - ma)
    if mw or ma:
        yield "w", (j, c, l, w - mw, a - ma)


def marks(pos):
    j, c, l, w, a = pos
    for mj in range(j + 1):
        for mc in range(c + 1):
            for ml in range(l + 1):
                for mw in range(w + 1):
                    for ma in range(a + 1):
                        if mj + mc + ml + mw + ma:
                            yield mj, mc, ml, mw, ma


@lru_cache(maxsize=None)
def exact(pos):
    return max((sum(m) + min(exact(p) for _, p in answers(pos, m)) for m in marks(pos)), default=0)


def part_B():
    for k in range(1, 6):
        for r in range(0, 22):
            need(exact((k, 0, 0, 0, r)) == r + T(k) + k * U(r), "B star-like")
    top = 0
    for k in range(1, 6):
        for u in range(2, 7):
            need(exact((k - 1, 1, 1, 1, T(u) - 2)) == T(k + u) - (k - 1), "B L(k,u)")
            top = max(top, k + T(u))
    print("B. counting positions: L(k,u) has value t(k+u)-(k-1) for k = 1 to 5 and u = 2 to 6, up to %d vertices" % top)


def part_C():
    @lru_cache(maxsize=None)
    def follow(pos):
        """what Lister can get if Painter answers as in the proofs of Lemma 2.1 and Theorem 1.4"""
        j, c, l, w, a = pos
        s_rest = exact((0, c, l, w, a))
        u = U(a + 2) if c and l and w and T(U(a + 2)) == a + 2 else 0      # this is K_j with T_u, if u > 0
        best = 0
        for m in marks(pos):
            in_rest = sum(m[1:])
            limit = u if u >= 2 else U(s_rest)
            if m[0] and in_rest <= limit:
                kind = "center"
            elif u >= 2 and m[0] and in_rest == u + 1:      # Lemma 6.2: {c,w}, or all marked leaves
                kind = "c" if m[1] and m[3] else ("l" if m[2] else "w")
            else:                                           # a best answer in the graph without the j centers
                kind = min((exact((0,) + p[1:]), k_) for k_, p in answers(pos, (0,) + m[1:]))[1]
            after = dict(answers(pos, m))[kind]
            best = max(best, sum(m) + follow(after))
        return best
    for j in range(0, 5):
        for u in range(2, 6):
            need(follow((j, 1, 1, 1, T(u) - 2)) <= T(u + j + 1) - j, "C strategy")
    print("C. Painter's strategy of Theorem 1.4 keeps its promise for k = 1 to 5 and u = 2 to 5")


# ---------------------------------------------------------------- D
def claw_free(g):
    return not any(b not in g.around[a] and c not in g.around[a] and c not in g.around[b]
                   for v in g.around for a in g.around[v] for b in g.around[v] for c in g.around[v] if a < b < c)


def painter_pass(g, left, number, marked):
    """the pass through the levels in the proof of Theorem 1.5; returns the new numbers, 0 for colored"""
    new = dict(number)
    moving = set()
    for level in range(max(number.values()), 0, -1):
        here = {v for v in left if number[v] == level}
        skipped = set()
        todo = set(moving)
        while todo:                     # one component of the graph between the moving vertices and this level
            part = {todo.pop()}
            grow = list(part)
            while grow:
                v = grow.pop()
                for x in g.around[v] & (here if v in moving else moving):
                    if x not in part:
                        part.add(x)
                        grow.append(x)
            todo -= part
            low = part & here
            if low and low <= marked:
                for v in part & moving:
                    new[v] = level
                moving -= part
            else:
                skipped |= low & marked
        moving |= (here & marked) - skipped
    for v in moving:
        new[v] = 0
    return new


def good_pass(g, left, number, marked):
    new = painter_pass(g, left, number, marked)
    colored = {v for v in left if new[v] == 0}
    return colored and colored <= marked and \
        all(new[a] != new[b] for a in left for b in g.around[a] & left) and \
        sum(number[v] - new[v] for v in left) >= len(marked), new, colored


def part_D():
    tried = 0
    for n in range(1, 5):
        pairs = [(a, b) for b in range(n) for a in range(b)]
        for code in range(1 << len(pairs)):
            g = Graph(range(n), [e for i, e in enumerate(pairs) if code >> i & 1])
            if not claw_free(g):
                continue
            for c in range(5 ** n):
                number = {v: c // 5 ** v % 5 + 1 for v in range(n)}
                if any(number[a] == number[b] for a in range(n) for b in g.around[a]):
                    continue
                for S in range(1, 1 << n):
                    need(good_pass(g, set(range(n)), number, {v for v in range(n) if S >> v & 1})[0], "D pass")
                    tried += 1
    random.seed(2)
    games = 0
    for turn in range(3000):
        kind = turn % 3
        if kind == 0:                   # board for a rook
            cells = [(i, j) for i, m in enumerate(sorted((random.randint(1, 6) for _ in range(random.randint(1, 5))),
                                                         reverse=True)) for j in range(m)]
            g = Graph(cells, [(x, y) for x in cells for y in cells if x < y and (x[0] == y[0] or x[1] == y[1])])
        elif kind == 1:
            g = path_like(random.randint(1, 5), random.randint(1, 25))
        else:                           # lines of a random graph, joined if they meet
            m = random.randint(3, 8)
            lines = [(a, b) for b in range(m) for a in range(b) if random.random() < 0.6]
            g = Graph(lines, [(x, y) for x in lines for y in lines if x < y and set(x) & set(y)])
        need(claw_free(g), "D claw")
        number = {}
        for v in random.sample(sorted(g.around), len(g.around)):
            free = [x for x in range(1, len(g.around) + 3) if x not in {number.get(y) for y in g.around[v]}]
            number[v] = free[0] if random.random() < 0.8 else random.choice(free[:3])
        promise, score, left = sum(number.values()), 0, set(g.around)
        while left:
            p = random.choice((0.3, 0.6, 0.9, 1.0))
            marked = {v for v in left if random.random() < p} or set(left)
            ok, new, colored = good_pass(g, left, number, marked)
            need(ok, "D game")
            score += len(marked)
            left -= colored
            number = {v: new[v] for v in left}
        need(score <= promise, "D score")
        games += 1
    print("D. Painter's pass of Theorem 1.5: %d cases with at most 4 vertices, %d whole games on larger graphs" % (tried, games))


def part_E():
    lists = json.loads((Path(__file__).resolve().parent / "ktrees.json").read_text())["graphs"]
    for name, graphs in lists.items():
        k, n = map(int, name.split(","))
        total = sum(math.factorial(n) // Graph(range(n), e).automorphisms() for e in graphs if n <= 9)
        if n <= 9:
            need(total == math.comb(n, k) * (k * (n - k) + 1) ** (n - k - 2), "E count")
    print("E. the lists of k-trees with at most 9 vertices are complete")


part_A()
part_B()
part_C()
part_D()
part_E()
print("CONFIRMED")
