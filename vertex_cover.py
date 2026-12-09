"""
Minimum Vertex Cover: exact vs. 2-approximation vs. greedy heuristic.
No graph/optimization libraries are used (only itertools, random, time).

Shared representation (used by ALL three methods):
    Graph(n, edges): vertices 0..n-1, `edges` = list of (u, v) with u < v,
    no duplicates / self-loops. Adjacency lists `adj` are derived from it.
"""
import random
import time
from itertools import combinations


# --------------------------------------------------------------------------
# Shared graph representation
# --------------------------------------------------------------------------
class Graph:
    def __init__(self, n, edges, name=""):
        self.n = n
        self.name = name
        seen = set()
        for u, v in edges:
            if u == v:
                raise ValueError("self-loop")
            seen.add((min(u, v), max(u, v)))
        self.edges = sorted(seen)
        self.m = len(self.edges)
        self.adj = [[] for _ in range(n)]
        for u, v in self.edges:
            self.adj[u].append(v)
            self.adj[v].append(u)


def is_vertex_cover(g, cover):
    """Independent feasibility check used on every output."""
    c = set(cover)
    return all(u in c or v in c for u, v in g.edges)


# --------------------------------------------------------------------------
# 1. Exact search: try subsets by increasing size.  O(2^n (n+m)), n <= 16.
# --------------------------------------------------------------------------
def exact_vc(g):
    if g.n > 16:
        raise ValueError("exact method restricted to n <= 16")
    for k in range(g.n + 1):
        for subset in combinations(range(g.n), k):
            in_c = [False] * g.n
            for v in subset:
                in_c[v] = True
            if all(in_c[u] or in_c[v] for u, v in g.edges):   # O(m)
                return set(subset)        # first hit has minimum size
    return set(range(g.n))                # unreachable (C = V always works)


# --------------------------------------------------------------------------
# 2. 2-approximation: maximal matching, add both endpoints.  O(n + m).
# --------------------------------------------------------------------------
def approx_vc(g):
    in_c = [False] * g.n
    cover = set()
    for u, v in g.edges:                  # any order
        if not in_c[u] and not in_c[v]:   # edge still uncovered
            in_c[u] = in_c[v] = True
            cover.update((u, v))
    return cover


# --------------------------------------------------------------------------
# 3. Greedy: repeatedly take the vertex covering most uncovered edges.
#    Bucket queue (buckets indexed by current degree) => O(n + m) overall.
#    Ties broken by smallest vertex id after the bucket is read (deterministic
#    enough for reproducibility: buckets are sets, we take min of the bucket
#    only when needed for reproducible output).
# --------------------------------------------------------------------------
def greedy_vc(g):
    deg = [len(g.adj[v]) for v in range(g.n)]
    buckets = [set() for _ in range(max(deg, default=0) + 1)]
    for v in range(g.n):
        buckets[deg[v]].add(v)
    removed = [False] * g.n               # vertex already in cover
    cover = set()
    top = len(buckets) - 1
    remaining = g.m                       # uncovered edges
    while remaining > 0:
        while top > 0 and not buckets[top]:
            top -= 1                      # max pointer only moves down
        v = min(buckets[top])             # tie-break: smallest id
        buckets[top].discard(v)
        removed[v] = True
        cover.add(v)
        for w in g.adj[v]:
            if not removed[w]:            # edge (v,w) was uncovered
                buckets[deg[w]].discard(w)
                deg[w] -= 1
                buckets[deg[w]].add(w)
                remaining -= 1
        deg[v] = 0
    return cover


# --------------------------------------------------------------------------
# Test instances (same Graph objects fed to all three methods)
# --------------------------------------------------------------------------
def empty(n):
    return Graph(n, [], f"empty E{n}")

def single_edge():
    return Graph(2, [(0, 1)], "single edge K2")

def path(n):
    return Graph(n, [(i, i + 1) for i in range(n - 1)], f"path P{n}")

def cycle(n):
    return Graph(n, [(i, (i + 1) % n) for i in range(n)], f"cycle C{n}")

def star(n):
    return Graph(n, [(0, i) for i in range(1, n)], f"star S{n}")

def complete(n):
    return Graph(n, list(combinations(range(n), 2)), f"complete K{n}")

def complete_bipartite(a, b):
    return Graph(a + b, [(i, a + j) for i in range(a) for j in range(b)],
                 f"K_{a},{b}")

def petersen():
    e = [(i, (i + 1) % 5) for i in range(5)]
    e += [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    e += [(i, 5 + i) for i in range(5)]
    return Graph(10, e, "Petersen")

def random_graph(n, p, seed):
    rng = random.Random(seed)
    e = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < p]
    return Graph(n, e, f"G({n},{p}) seed={seed}")

def instances():
    gs = [empty(0), empty(6), single_edge(),
          star(2), star(10), path(2), path(3), path(8), path(9),
          cycle(3), cycle(9), cycle(10), complete(2), complete(5), complete(8),
          complete_bipartite(3, 7), petersen()]
    for seed in range(5):
        gs.append(random_graph(12, 0.25, seed))
    for seed in range(8):
        gs.append(random_graph(14, 0.20, seed))   # seed 5: greedy is suboptimal
    for seed in range(5):
        gs.append(random_graph(16, 0.20, 100 + seed))
    for seed in range(3):
        gs.append(random_graph(16, 0.50, 200 + seed))
    return gs


# --------------------------------------------------------------------------
# Driver
# --------------------------------------------------------------------------
def timed(f, g):
    t = time.perf_counter()
    c = f(g)
    return c, (time.perf_counter() - t) * 1000


def ratio(size, opt):
    """size/OPT, or None (printed as N/A) when OPT = 0."""
    return None if opt == 0 else size / opt


def fmt(r):
    return f"{'N/A':>6}" if r is None else f"{r:>6.2f}"


def main():
    hdr = (f"{'instance':<24}{'n':>3}{'m':>4} | {'OPT':>3} | "
           f"{'2apx':>4}{'ratio':>6} | {'grdy':>4}{'ratio':>6} | "
           f"{'valid':>5} | {'t_ex(ms)':>9}")
    print(hdr)
    print("-" * len(hdr))
    worst_a = worst_g = 0.0
    n_checks = 0
    for g in instances():
        opt, t1 = timed(exact_vc, g)
        apx, _ = timed(approx_vc, g)
        grd, _ = timed(greedy_vc, g)
        # automatic verification of EVERY result
        for name, c in (("exact", opt), ("approx", apx), ("greedy", grd)):
            assert all(0 <= v < g.n for v in c), f"{name}: bad vertex id"
            assert is_vertex_cover(g, c), f"{name} infeasible on {g.name}"
            n_checks += 1
        assert len(opt) <= len(apx) and len(opt) <= len(grd), "OPT not minimal"
        assert len(apx) <= 2 * len(opt), f"2-approx bound violated on {g.name}"
        if g.m == 0:
            assert len(opt) == len(apx) == len(grd) == 0
        ra, rg = ratio(len(apx), len(opt)), ratio(len(grd), len(opt))
        if ra is not None:
            worst_a, worst_g = max(worst_a, ra), max(worst_g, rg)
        print(f"{g.name:<24}{g.n:>3}{g.m:>4} | {len(opt):>3} | "
              f"{len(apx):>4}{fmt(ra)} | {len(grd):>4}{fmt(rg)} | "
              f"{'OK':>5} | {t1:>9.2f}")
    print(f"\n{n_checks} covers verified feasible; |approx| <= 2*OPT held on "
          f"every instance.\nWorst ratio (OPT>0): 2-approx {worst_a:.2f}, "
          f"greedy {worst_g:.2f}")


if __name__ == "__main__":
    main()
