"""Makes the tables and the chart in the README: python docs/make_results.py"""

from pathlib import Path

import pandas as pd

from restock.compare import compare_all
from restock.cost import Prices
from restock.data import load_sales

SPACES = [1500, 3000, 4500, 6000]
SHORTAGES = [2, 5, 10]
CHART_SPACES = range(1500, 6501, 250)
STYLE = {
    "Rule of thumb": {"color": "#b45309", "linewidth": 2},
    "Cost rule": {"color": "#0f766e", "linewidth": 5, "alpha": 0.35},
    "Exact best": {"color": "#0f766e", "linewidth": 1.5},
}


def costs(sales: pd.DataFrame, capacity: int, shortage: float = 5) -> pd.DataFrame:
    """One row for each store and method."""
    plans = compare_all(sales, capacity=capacity, prices=Prices(shortage=shortage))
    return pd.DataFrame(
        {
            "store": plan.store,
            "method": plan.method,
            "2022": plan.cost_planned,
            "2023": plan.cost_next_year,
        }
        for plan in plans
    )


def cost_rows(sales: pd.DataFrame, year: str) -> list[str]:
    """Average cost of every method in one year."""
    rows = []
    for space in SPACES:
        means = costs(sales, space).groupby("method", sort=False)[year].mean()
        rows.append(f"| {space:,} units | " + " | ".join(f"{mean:,.0f}" for mean in means) + " |")
    return rows


def saving_rows(sales: pd.DataFrame) -> list[str]:
    """What each method saves against the rule of thumb in 2023: average, lowest and highest store."""
    rows = []
    for shortage in SHORTAGES:
        for space in SPACES:
            table = costs(sales, space, shortage).pivot(
                index="store", columns="method", values="2023"
            )
            saved = 100 * (1 - table.div(table["Rule of thumb"], axis=0))
            cells = [
                "{:.1f}% ({:.1f} to {:.1f})".format(
                    # Adding zero turns -0.0 into 0.0.
                    *(round(value, 1) + 0 for value in (column.mean(), column.min(), column.max()))
                )
                for column in (saved["Cost rule"], saved["Exact best"])
            ]
            rows.append(f"| {shortage} | {space:,} units | " + " | ".join(cells) + " |")
    return rows


def draw(sales: pd.DataFrame) -> None:
    import matplotlib.pyplot as plt

    frames = {space: costs(sales, space) for space in CHART_SPACES}
    by_store = pd.concat(frames, names=["space"]).reset_index("space")
    means = by_store.groupby(["method", "space"])["2023"].mean()

    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    for method, style in STYLE.items():
        ax.plot(means[method].index, means[method], label=method, **style)

    ax.set_xlabel("Space in the store (units)")
    ax.set_ylabel("Cost per store per day in 2023")
    ax.set_title("With little space, every method costs the same", loc="left")
    ax.set_ylim(bottom=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(Path(__file__).with_name("results.png"))


if __name__ == "__main__":
    data = load_sales()
    for rows in (cost_rows(data, "2023"), cost_rows(data, "2022"), saving_rows(data)):
        print("\n".join(rows), end="\n\n")
    draw(data)
