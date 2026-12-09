import csv
import os
from collections import defaultdict

# Use non-GUI Agg backend so plots render cleanly in headless runs.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(ROOT_DIR, "results")
FIGURES_DIR = os.path.join(RESULTS_DIR, "figures")
os.makedirs(FIGURES_DIR, exist_ok=True)

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 160,
    "axes.grid": True,
    "grid.alpha": 0.25,
})

COLORS = {"BruteForce": "#d62728", "RangeTree2D": "#2ca02c"}
MARKERS = {"BruteForce": "o", "RangeTree2D": "^"}
LABELS = {
    "BruteForce": "BruteForce O(n)",
    "RangeTree2D": "RangeTree2D O(log^2 n + k log k)",
}

# Load measured benchmark results from results/benchmark.csv.
with open(os.path.join(RESULTS_DIR, "benchmark.csv"), newline="") as f:
    rows = list(csv.DictReader(f))

scaling = [r for r in rows if r["scenario"] == "scaling"]
by_algo = defaultdict(list)
for r in scaling:
    by_algo[r["structure"]].append((
        int(r["n"]),
        float(r["query_us"]),
        float(r["build_ms"]),
        float(r["estimated_memory_bytes"]) / (1024.0 * 1024.0),
    ))

# 1. Query time vs N (log-log) with direct value labels & speedup callout
fig, ax = plt.subplots(figsize=(8.6, 5.2))
for algo in ["BruteForce", "RangeTree2D"]:
    pts = sorted(by_algo[algo])
    ns = [p[0] for p in pts]
    qs = [p[1] for p in pts]
    ax.loglog(ns, qs, marker=MARKERS[algo], color=COLORS[algo],
              linewidth=2.2, markersize=7, label=LABELS[algo])
    for n_val, q_val in zip(ns, qs):
        offset_y = 1.20 if algo == "BruteForce" else 0.68
        ax.annotate(f"{q_val:.1f}" if q_val >= 10 else f"{q_val:.2f}",
                    xy=(n_val, q_val), xytext=(n_val, q_val * offset_y),
                    ha="center", fontsize=8.5, color=COLORS[algo], fontweight="bold")

bf_100k = sorted(by_algo["BruteForce"])[-1][1]
rt_100k = sorted(by_algo["RangeTree2D"])[-1][1]
ax.annotate(f"RangeTree2D is {bf_100k / rt_100k:.1f}x faster\nat N = 100,000",
            xy=(100000, rt_100k), xytext=(22000, max(1.0, rt_100k * 0.18)),
            arrowprops=dict(arrowstyle="->", color="#2ca02c", lw=1.4),
            fontsize=9, fontweight="bold", color="#2ca02c",
            bbox=dict(boxstyle="round,pad=0.3", fc="#f0fff0", ec="#2ca02c", alpha=0.9))

all_qs = [p[1] for algo in by_algo for p in by_algo[algo]]
ax.set_ylim(max(0.1, min(all_qs) * 0.45), max(all_qs) * 2.8)
ax.set_title("Query Time vs Dataset Size (1% Query Window)")
ax.set_xlabel("Number of Points (N) [log scale]")
ax.set_ylabel("Median Per-Query Time (us) [log scale]")
ax.legend(loc="upper left", frameon=True)
fig.tight_layout()
fig.savefig(os.path.join(FIGURES_DIR, "query_time_vs_n.png"), bbox_inches="tight")
plt.close(fig)

# 2. Build time and Estimated Memory vs N with endpoint labels
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
for algo in ["BruteForce", "RangeTree2D"]:
    pts = sorted(by_algo[algo])
    ns = [p[0] / 1000.0 for p in pts]
    bs = [p[2] for p in pts]
    ms = [p[3] for p in pts]
    axes[0].plot(ns, bs, marker=MARKERS[algo], color=COLORS[algo], linewidth=2.2, markersize=6, label=algo)
    axes[1].plot(ns, ms, marker=MARKERS[algo], color=COLORS[algo], linewidth=2.2, markersize=6, label=algo)

    axes[0].annotate(f"{bs[-1]:.1f} ms", xy=(ns[-1], bs[-1]), xytext=(ns[-1] - 3, bs[-1] + 0.6),
                     ha="right", fontsize=8.5, fontweight="bold", color=COLORS[algo])
    axes[1].annotate(f"{ms[-1]:.1f} MB", xy=(ns[-1], ms[-1]), xytext=(ns[-1] - 3, ms[-1] + 0.6),
                     ha="right", fontsize=8.5, fontweight="bold", color=COLORS[algo])

axes[0].set_ylim(0, max(p[2] for p in sorted(by_algo["RangeTree2D"])) * 1.18)
axes[1].set_ylim(0, max(p[3] for p in sorted(by_algo["RangeTree2D"])) * 1.18)
axes[0].set_title("Build Time vs N (Median of 3 Builds)")
axes[0].set_xlabel("Dataset Size N (x 1,000)")
axes[0].set_ylabel("Build Time (ms)")
axes[0].legend(frameon=True)
axes[1].set_title("Estimated Data-Structure Memory vs N")
axes[1].set_xlabel("Dataset Size N (x 1,000)")
axes[1].set_ylabel("Estimated Memory (MB)")
axes[1].legend(frameon=True)
fig.tight_layout()
fig.savefig(os.path.join(FIGURES_DIR, "memory_and_build.png"), bbox_inches="tight")
plt.close(fig)

# 3. Scenario comparison with value labels above every bar
scen_names = ["uniform_1pct", "clustered_1pct", "duplicates", "empty_region", "collinear_x", "thin_slab_y", "large_25pct"]
lookup = {(r["scenario"], r["structure"]): float(r["query_us"]) for r in rows if r["scenario"] != "scaling"}
x = list(range(len(scen_names)))
w = 0.34

fig, ax = plt.subplots(figsize=(11.5, 5.2))
for i, algo in enumerate(["BruteForce", "RangeTree2D"]):
    vals = [lookup[(s, algo)] for s in scen_names]
    bars = ax.bar([xi + (i - 0.5) * w for xi in x], vals, width=w, color=COLORS[algo], label=algo, alpha=0.92)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2.0, v * 1.15,
                f"{v:.1f}" if v >= 10 else f"{v:.2f}",
                ha="center", va="bottom", fontsize=7.5, fontweight="bold", rotation=40)

all_scen_vals = list(lookup.values())
ax.set_yscale("log")
ax.set_ylim(max(0.1, min(all_scen_vals) * 0.45), max(all_scen_vals) * 2.6)
ax.set_xticks(x)
ax.set_xticklabels([
    "Uniform\n(1% area)",
    "Clustered\n(4 groups)",
    "Duplicates\n(20x20 grid)",
    "Empty\nRegion",
    "Collinear X\n(fixed X)",
    "Thin Slab Y\n(90% x 0.2%)",
    "Large Rect\n(25% area)",
])
ax.set_ylabel("Median Per-Query Time (us) [log scale]")
ax.set_title("Scenario-Specific Query Performance (N = 50,000)")
ax.legend(loc="upper left", frameon=True)
fig.tight_layout()
fig.savefig(os.path.join(FIGURES_DIR, "scenario_comparison.png"), bbox_inches="tight")
plt.close(fig)

print("Generated 3 improved plots in results/figures/")
