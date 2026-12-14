"""Vẽ kết quả quét ngưỡng của Ex03 từ pareto.csv (chi phí người xử lý bằng 0)."""

import csv
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from ex03_cascade_pareto.cascade import (
    GATE, choose_threshold, generate_eval_dataset, large_only, pareto_frontier,
)

ROOT = Path(__file__).resolve().parent
INK, TEAL, ORANGE = "#132E47", "#007A74", "#C34A18"


def point(row):
    return row["cost_per_resolved"], row["resolution_rate"]


def main():
    with (ROOT / "pareto.csv").open(encoding="utf-8", newline="") as source:
        rows = [{key: float(value) for key, value in row.items()} for row in csv.DictReader(source)]
    baseline = large_only(generate_eval_dataset())
    best = choose_threshold(rows, GATE)
    saving = 1 - best["cost_per_resolved"] / baseline["cost_per_resolved"]

    fig = Figure(figsize=(12, 6.8), facecolor="white")
    fig.text(.085, .91, f"Ngưỡng {best['threshold']:.1f} giảm {saving:.2%} chi phí so với Sonnet",
             color=INK, fontsize=21, weight="bold")
    fig.text(.085, .855, "Haiku → Sonnet   /   1.000 ticket giả lập   /   Chỉ tính phí gọi model",
             color="#496278", fontsize=12)
    ax = fig.add_axes([.085, .19, .88, .56])
    ax.set(xlim=(0, .0093), ylim=(.785, 1.012))
    ax.set_xlabel("Chi phí mỗi ticket được giải quyết (USD)", labelpad=10, color=INK, fontsize=11)
    ax.set_ylabel("Tỷ lệ giải quyết", labelpad=10, color=INK, fontsize=11)
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.tick_params(length=0, colors=INK, pad=7)
    ax.spines[:].set_visible(False)
    ax.grid(axis="x", color="#DFE8ED", lw=.7)
    ax.axhspan(GATE, 1.012, color="#EFF8F5")
    ax.axhline(GATE, color=TEAL, linestyle=(0, (5, 4)), lw=1)
    ax.text(.0091, GATE + .005, f"Yêu cầu ≥ {GATE:.0%}", color=TEAL, ha="right")

    frontier = pareto_frontier(rows)
    ax.plot(*zip(*(point(r) for r in frontier)), color=TEAL, lw=2.2, label="Biên Pareto của cascade")
    ax.scatter(*zip(*(point(r) for r in rows)), color=TEAL, edgecolor="white", s=70, zorder=3)
    labels = {}
    for row in rows:
        labels.setdefault(point(row), []).append(row["threshold"])
    for xy, values in labels.items():
        if xy == point(best):
            continue
        label = f"{values[0]:.1f}" if len(values) == 1 else f"{min(values):.1f}–{max(values):.1f}"
        ax.annotate(label, xy, xytext=(0, -19), textcoords="offset points", ha="center", color=INK)

    ax.scatter(*point(baseline), color=INK, marker="D", s=85, edgecolor="white", zorder=4)
    ax.annotate(f"Sonnet  {baseline['resolution_rate']:.1%}", point(baseline),
                xytext=(-10, 7), textcoords="offset points", ha="right", color=INK, weight="bold")
    ax.scatter(*point(best), color=ORANGE, s=160, edgecolor="white", lw=2, zorder=4)
    ax.annotate(f"θ = {best['threshold']:.1f}   ·   {best['resolution_rate']:.1%}   ·   "
                f"{best['cost_per_resolved']:.6f} USD", point(best), xytext=(38, -30),
                textcoords="offset points", color=ORANGE, weight="bold", fontsize=11,
                arrowprops=dict(arrowstyle="-", color=ORANGE, shrinkB=9))
    ax.legend(loc="lower right", frameon=False, labelcolor=TEAL)
    fig.text(.085, .035, "Nhãn điểm là ngưỡng chuyển sang Sonnet. Các ngưỡng 0.0–0.3 cho cùng kết quả.",
             fontsize=10, color="#496278")
    fig.savefig(ROOT / "pareto.png", dpi=150)


if __name__ == "__main__":
    main()
