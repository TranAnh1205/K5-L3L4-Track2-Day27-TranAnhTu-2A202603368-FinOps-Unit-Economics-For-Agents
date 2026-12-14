import csv, matplotlib
from pathlib import Path
matplotlib.use("Agg")
import matplotlib.pyplot as plt
exercise_dir = Path(__file__).resolve().parents[1]
with (exercise_dir / "pareto.csv").open(encoding="utf-8") as source:
    rows = list(csv.DictReader(source))
x = [float(r["cost_per_resolved"]) for r in rows]; y = [float(r["resolution_rate"]) * 100 for r in rows]
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(x, y, "o-", color="#2a6fdb")
for r, xi, yi in zip(rows, x, y):
    ax.annotate(r["threshold"], (xi, yi), textcoords="offset points", xytext=(5, -12), fontsize=8)
ax.axhline(90, color="red", ls="--", lw=1); ax.text(x[0], 90.4, "gate 90%", color="red", fontsize=8)
ax.scatter([0.00819], [98.3], color="orange", zorder=5); ax.annotate("100% Sonnet", (0.00819, 98.3), textcoords="offset points", xytext=(-70, -14), fontsize=8)
b = next(i for i, r in enumerate(rows) if r["threshold"] == "0.6")
ax.scatter([x[b]], [y[b]], color="green", s=90, zorder=6); ax.annotate("chọn: 0.6", (x[b], y[b]), textcoords="offset points", xytext=(8, 8), color="green")
ax.set_xlabel("cost per resolved ticket (USD)"); ax.set_ylabel("resolution rate (%)"); ax.set_title("Router Pareto: Haiku -> Sonnet cascade")
ax.grid(alpha=.3); fig.tight_layout(); fig.savefig(exercise_dir / "pareto.png", dpi=150)
