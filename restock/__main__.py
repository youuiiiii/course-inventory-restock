"""Compare four ways to stock a store."""

import argparse
from pathlib import Path

import pandas as pd

from .compare import compare_all
from .cost import Prices
from .data import DATA_FILE, load_sales


def main() -> None:
    parser = argparse.ArgumentParser(prog="restock", description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_FILE)
    parser.add_argument("--space", type=int, default=4000, help="units that fit in one store")
    parser.add_argument("--leftover", type=float, default=1.0, help="daily cost of one unit too many")
    parser.add_argument("--shortage", type=float, default=5.0, help="cost of one unit too few")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--save", type=Path, help="write the best plan to this CSV file")
    args = parser.parse_args()

    try:
        sales = load_sales(args.data)
        prices = Prices(args.leftover, args.shortage)
        plans = compare_all(sales, capacity=args.space, prices=prices, seed=args.seed)
    except (OSError, ValueError) as problem:
        parser.error(str(problem))

    results = pd.DataFrame(
        {
            "method": plan.method,
            "2022 (planned)": plan.cost_planned,
            "2023 (unseen)": plan.cost_next_year,
            "units": plan.levels.sum(),
            "ms": plan.seconds * 1000,
        }
        for plan in plans
    )
    print(f"Average cost per store per day, {args.space} units of space\n")
    print(results.groupby("method", sort=False).mean().round(1).to_string())

    if args.save:
        rows = [
            {"store": plan.store, "product": product, "stock": level}
            for plan in plans
            if plan.method == "Exact best"
            for product, level in zip(plan.products, plan.levels)
        ]
        pd.DataFrame(rows).to_csv(args.save, index=False)
        print(f"\nSaved the best plan to {args.save}")


if __name__ == "__main__":
    main()
