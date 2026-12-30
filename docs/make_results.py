"""Draws docs/results.png: python docs/make_chart.py"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from restock.compare import compare_store
from restock.data import load_sales

SPACES = range(1500, 6501, 250)
STYLE = {
    "Rule of thumb": {"color": "#b45309", "linewidth": 2},
    "Tabu search": {"color": "#6d28d9", "linewidth": 5, "alpha": 0.35},
    "Best possible": {"color": "#6d28d9", "linewidth": 1.5},
}

sales = load_sales()
stores = sorted(sales["store"].unique())
costs = {method: [] for method in STYLE}

for space in SPACES:
    plans = [plan for store in stores for plan in compare_store(sales, store, capacity=space)]
    for method in STYLE:
        costs[method].append(np.mean([p.cost_next_year for p in plans if p.method == method]))

fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
for method, style in STYLE.items():
    ax.plot(SPACES, costs[method], label=method, **style)

ax.set_xlabel("Space in the store (units)")
ax.set_ylabel("Cost per store per day in 2023")
ax.set_title("The rule of thumb stops using extra space too early", loc="left")
ax.set_ylim(bottom=0)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(Path(__file__).with_name("results.png"))
