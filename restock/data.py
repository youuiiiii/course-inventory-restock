from pathlib import Path

import numpy as np
import pandas as pd

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "daily_sales.csv"


def load_sales(path: Path = DATA_FILE) -> pd.DataFrame:
    sales = pd.read_csv(path, parse_dates=["date"])

    if sales.duplicated(["date", "store", "product"]).any():
        raise ValueError("Some products have two rows for the same day")
    if (sales["units_sold"] < 0).any():
        raise ValueError("Some rows have negative sales")

    return sales


def demand_matrix(sales: pd.DataFrame, store: str, year: int) -> tuple[list[str], np.ndarray]:
    """Return the product names and a (products, days) array for one full year."""
    rows = sales[(sales["store"] == store) & (sales["date"].dt.year == year)]
    days = pd.date_range(f"{year}-01-01", f"{year}-12-31", name="date")
    table = rows.pivot(index="product", columns="date", values="units_sold")
    table = table.reindex(columns=days)

    if table.empty or table.isna().any().any():
        raise ValueError(f"{store} has missing days in {year}")

    return list(table.index), table.to_numpy(dtype=int)
