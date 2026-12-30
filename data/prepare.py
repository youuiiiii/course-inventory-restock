"""Makes daily_sales.csv from the Kaggle file: python data/prepare.py retail_store_inventory.xlsx

The file from 2024 is in the first commits of this repository:
git show 7009fe9:retail_store_inventory.xlsx > retail_store_inventory.xlsx
"""

import sys
from pathlib import Path

import pandas as pd

COLUMNS = {
    "Date": "date",
    "Store ID": "store",
    "Product ID": "product",
    "Units Sold": "units_sold",
    "Inventory Level": "stock",
    "Weather Condition": "weather",
    "Seasonality": "season",
    "Discount": "discount",
    "Holiday/Promotion": "holiday",
}

if __name__ == "__main__":
    raw = pd.read_excel(sys.argv[1])
    sales = raw[list(COLUMNS)].rename(columns=COLUMNS)
    sales = sales.sort_values(["date", "store", "product"])
    sales.to_csv(Path(__file__).with_name("daily_sales.csv"), index=False, lineterminator="\n")
    print(f"Wrote {len(sales):,} rows")
