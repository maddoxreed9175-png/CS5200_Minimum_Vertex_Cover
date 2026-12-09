# Minimum Vertex Cover: Exact vs. 2-Approximation vs. Greedy

Three vertex-cover algorithms implemented from scratch in Python (no graph or optimization libraries), evaluated on structured graphs and Erdős–Rényi random graphs.

## Files

| File | Purpose |
|---|---|
| `vertex_cover.py` | Shared `Graph` class, the three algorithms (`exact_vc`, `approx_vc`, `greedy_vc`), the feasibility checker, graph generators, and a test driver |
| `experiments.py` | Erdős–Rényi experiments; imports everything from `vertex_cover.py` |
| `results.md` | Tables written by `experiments.py` |
| `small_results.png`, `large_results.png` | Plots written by `experiments.py` |

## Requirements

- Python 3.8 or newer.
- `vertex_cover.py` uses only the standard library.
- `experiments.py` additionally needs `matplotlib` (`pip install matplotlib`) for the plots.

## 1. Run the correctness tests

```
python3 vertex_cover.py
```

Runs all three methods on 38 instances with n ≤ 16: empty graphs, a single edge, stars, paths, cycles, complete graphs, K₃,₇, the Petersen graph, and seeded random graphs. For every result it automatically checks:

- the output is a valid vertex cover (every edge has an endpoint in it);
- OPT ≤ approx and OPT ≤ greedy;
- |approx| ≤ 2·OPT.

It prints one row per instance with OPT, both cover sizes, ratios to OPT (`N/A` when OPT = 0), and the exact method's runtime. The script stops with an `AssertionError` if any check fails. It ends with the number of covers verified and the worst observed ratios.

## 2. Reproduce the Erdős–Rényi experiments

```
python3 experiments.py
```

Run it from the directory containing both `.py` files. Outputs are written to the current directory.

- **Small graphs (all three methods):** n ∈ {8, 12, 16}, p ∈ {0.2, 0.5}, 30 graphs per setting. Reports mean OPT, approximation and greedy sizes, mean and worst ratios to OPT, how often greedy exceeds OPT, and mean running times.
- **Large graphs (2-approximation and greedy only):** n ∈ {100, 300, 600}, p ∈ {0.02, 0.05}, 20 graphs per setting. Reports mean sizes (± standard deviation), how often greedy beats the 2-approximation, and mean running times. OPT is not computed here, so no ratios to OPT are reported.

Every result is verified for feasibility during the run, and `|approx| ≤ 2·OPT` is asserted for every small instance. Expected runtime is a few seconds to under a minute.

## Reproducibility notes

- **Graphs are deterministic.** Each graph is generated from a fixed seed, so cover sizes and ratios are identical on every run and every machine.
- **Timings vary.** Wall-clock times (measured with `time.perf_counter`, in milliseconds, one call per graph and averaged over graphs) depend on hardware and load, so expect different absolute numbers and similar trends. Values below about 0.01 ms are near timer resolution.
- **Seeds used by `experiments.py`:**
  - small graphs: `1000·n + int(p·100)·7 + trial`;
  - large graphs: `7000·n + int(p·100)·13 + trial`;
  - where `trial` runs over `0 … trials−1`.

## Using the algorithms in your own code

```python
from vertex_cover import Graph, exact_vc, approx_vc, greedy_vc, is_vertex_cover

g = Graph(5, [(0, 1), (1, 2), (2, 3), (3, 4)])   # vertices 0..4, undirected edges
print(exact_vc(g))     # minimum cover (n <= 16 only)
print(approx_vc(g))    # 2-approximation
print(greedy_vc(g))    # greedy heuristic
print(is_vertex_cover(g, approx_vc(g)))
```

`Graph(n, edges)` removes duplicate edges and rejects self-loops. All three methods take the same `Graph` object.

## Complexity summary

| Method | Worst-case time |
|---|---|
| Exact | O(2ⁿ(n + m)) |
| 2-approximation | O(n + m) |
| Greedy (as implemented) | O(n² + m), because ties are broken with `min(bucket)`; O(n + m) if any element of the bucket is taken instead |
