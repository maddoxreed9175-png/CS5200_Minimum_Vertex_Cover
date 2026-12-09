"""ER-graph experiments for exact / 2-approx / greedy vertex cover.
Imports the algorithms and Graph class from vertex_cover.py."""
import statistics as st
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vertex_cover import (random_graph, exact_vc, approx_vc, greedy_vc,
                          is_vertex_cover)

SMALL_N, SMALL_P, SMALL_TRIALS = (8, 12, 16), (0.2, 0.5), 30
LARGE_N, LARGE_P, LARGE_TRIALS = (100, 300, 600), (0.02, 0.05), 20


def run(f, g):
    t = time.perf_counter()
    c = f(g)
    dt = (time.perf_counter() - t) * 1000          # ms
    assert is_vertex_cover(g, c), f"{f.__name__} infeasible"
    return len(c), dt


def small_experiment():
    rows = []
    for n in SMALL_N:
        for p in SMALL_P:
            S = {k: [] for k in ("m", "opt", "apx", "grd", "t_ex", "t_ap", "t_gr",
                                 "ra", "rg")}
            worst_a = worst_g = 0.0
            greedy_subopt = 0
            for seed in range(SMALL_TRIALS):
                g = random_graph(n, p, 1000 * n + int(p * 100) * 7 + seed)
                (o, t1), (a, t2), (r, t3) = (run(exact_vc, g), run(approx_vc, g),
                                              run(greedy_vc, g))
                assert a <= 2 * o and o <= a and o <= r
                S["m"].append(g.m); S["opt"].append(o); S["apx"].append(a)
                S["grd"].append(r); S["t_ex"].append(t1)
                S["t_ap"].append(t2); S["t_gr"].append(t3)
                if o > 0:                                # ratio undefined if OPT=0
                    S["ra"].append(a / o); S["rg"].append(r / o)
                    worst_a = max(worst_a, a / o); worst_g = max(worst_g, r / o)
                greedy_subopt += r > o
            rows.append(dict(n=n, p=p, **{k: st.mean(v) if v else float("nan")
                                          for k, v in S.items()},
                             worst_a=worst_a, worst_g=worst_g,
                             gsub=greedy_subopt, ratio_cnt=len(S["ra"])))
    return rows


def large_experiment():
    rows = []
    for n in LARGE_N:
        for p in LARGE_P:
            S = {k: [] for k in ("m", "apx", "grd", "t_ap", "t_gr")}
            for seed in range(LARGE_TRIALS):
                g = random_graph(n, p, 7000 * n + int(p * 100) * 13 + seed)
                (a, t2), (r, t3) = run(approx_vc, g), run(greedy_vc, g)
                S["m"].append(g.m); S["apx"].append(a); S["grd"].append(r)
                S["t_ap"].append(t2); S["t_gr"].append(t3)
            rows.append(dict(n=n, p=p, **{k: st.mean(v) for k, v in S.items()},
                             sd_a=st.pstdev(S["apx"]), sd_g=st.pstdev(S["grd"]),
                             grd_better=sum(r < a for r, a in zip(S["grd"], S["apx"])),
                             ratio_ag=st.mean(a / r for a, r in zip(S["apx"], S["grd"]))))
    return rows


def md_small(rows):
    out = ["| n | p | avg m | OPT | 2-approx | greedy | ratio 2-apx (mean / worst) | "
           "ratio greedy (mean / worst) | greedy>OPT | t exact (ms) | t 2-apx (ms) | t greedy (ms) |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['n']} | {r['p']} | {r['m']:.1f} | {r['opt']:.2f} | {r['apx']:.2f} | "
                   f"{r['grd']:.2f} | {r['ra']:.3f} / {r['worst_a']:.2f} | "
                   f"{r['rg']:.3f} / {r['worst_g']:.2f} | {r['gsub']}/{SMALL_TRIALS} | "
                   f"{r['t_ex']:.3f} | {r['t_ap']:.4f} | {r['t_gr']:.4f} |")
    return "\n".join(out)


def md_large(rows):
    out = ["| n | p | avg m | 2-approx size (±sd) | greedy size (±sd) | greedy smaller in | "
           "mean approx/greedy | t 2-apx (ms) | t greedy (ms) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['n']} | {r['p']} | {r['m']:.0f} | {r['apx']:.1f} ± {r['sd_a']:.1f} | "
                   f"{r['grd']:.1f} ± {r['sd_g']:.1f} | {r['grd_better']}/{LARGE_TRIALS} | "
                   f"{r['ratio_ag']:.3f} | {r['t_ap']:.3f} | {r['t_gr']:.3f} |")
    return "\n".join(out)


def plots(small, large):
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.4))
    # (1) small: sizes
    lab = [f"n={r['n']}\np={r['p']}" for r in small]
    x = range(len(small)); w = 0.27
    for i, (k, name) in enumerate((("opt", "Exact (OPT)"), ("apx", "2-approx"), ("grd", "Greedy"))):
        ax[0].bar([j + (i - 1) * w for j in x], [r[k] for r in small], w, label=name)
    ax[0].set_xticks(list(x)); ax[0].set_xticklabels(lab, fontsize=8)
    ax[0].set_ylabel("mean cover size"); ax[0].set_title("Small ER graphs: solution size")
    ax[0].legend()
    # (2) small: ratios
    for i, (k, name) in enumerate((("ra", "2-approx / OPT"), ("rg", "Greedy / OPT"))):
        ax[1].bar([j + (i - 0.5) * 0.38 for j in x], [r[k] for r in small], 0.38, label=name)
    ax[1].axhline(2, ls="--", c="gray", lw=1); ax[1].axhline(1, ls=":", c="gray", lw=1)
    ax[1].set_xticks(list(x)); ax[1].set_xticklabels(lab, fontsize=8)
    ax[1].set_ylim(0.9, 2.1); ax[1].set_ylabel("mean ratio to OPT")
    ax[1].set_title("Observed ratios (dashed = 2-approx bound)"); ax[1].legend()
    # (3) running times, log scale
    ax[2].plot([f"{r['n']}/{r['p']}" for r in small], [r["t_ex"] for r in small], "o-", label="Exact")
    ax[2].plot([f"{r['n']}/{r['p']}" for r in small], [r["t_ap"] for r in small], "s-", label="2-approx (small)")
    ax[2].plot([f"{r['n']}/{r['p']}" for r in small], [r["t_gr"] for r in small], "^-", label="Greedy (small)")
    ax[2].set_yscale("log"); ax[2].set_ylabel("mean time (ms, log)")
    ax[2].set_xlabel("n / p"); ax[2].tick_params(axis="x", labelsize=8)
    ax[2].set_title("Small graphs: running time"); ax[2].legend()
    fig.tight_layout(); fig.savefig("small_results.png", dpi=130)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for p, mk in zip(LARGE_P, ("o", "s")):
        rr = [r for r in large if r["p"] == p]
        ax[0].plot([r["n"] for r in rr], [r["apx"] for r in rr], mk + "-", label=f"2-approx p={p}")
        ax[0].plot([r["n"] for r in rr], [r["grd"] for r in rr], mk + "--", label=f"Greedy p={p}")
        ax[1].plot([r["n"] for r in rr], [r["t_ap"] for r in rr], mk + "-", label=f"2-approx p={p}")
        ax[1].plot([r["n"] for r in rr], [r["t_gr"] for r in rr], mk + "--", label=f"Greedy p={p}")
    ax[0].set_xlabel("n"); ax[0].set_ylabel("mean cover size"); ax[0].set_title("Large ER graphs: solution size"); ax[0].legend(fontsize=8)
    ax[1].set_xlabel("n"); ax[1].set_ylabel("mean time (ms)"); ax[1].set_title("Large ER graphs: running time")
    ax[1].legend(fontsize=8)
    fig.tight_layout(); fig.savefig("large_results.png", dpi=130)


if __name__ == "__main__":
    small, large = small_experiment(), large_experiment()
    s = ("## Small graphs (all three methods), %d trials per cell\n\n%s\n\n"
         "## Large graphs (2-approx and greedy only), %d trials per cell\n\n%s\n"
         % (SMALL_TRIALS, md_small(small), LARGE_TRIALS, md_large(large)))
    open("results.md", "w").write(s)
    plots(small, large)
    print(s)
