"""Plan on one year of sales, then see what each plan would have cost in the next."""

from dataclasses import dataclass
from time import perf_counter

import numpy as np
import pandas as pd

from .cost import Prices, cost_table, daily_cost
from .data import demand_matrix
from .methods import cost_rule, exact_best, rule_of_thumb, tabu_search

DEFAULT_PRICES = Prices()


@dataclass(frozen=True)
class Plan:
    store: str
    method: str
    products: list[str]
    levels: np.ndarray
    cost_planned: float
    cost_next_year: float
    seconds: float


def compare_store(
    sales: pd.DataFrame,
    store: str,
    *,
    capacity: int,
    prices: Prices = DEFAULT_PRICES,
    plan_year: int = 2022,
    test_year: int = 2023,
    seed: int = 0,
) -> list[Plan]:
    if capacity < 1:
        raise ValueError("A store needs space for at least one unit")

    products, past = demand_matrix(sales, store, plan_year)
    same_products, future = demand_matrix(sales, store, test_year)
    if products != same_products:
        raise ValueError(f"{store} sells different products in {test_year}")

    table = cost_table(past, prices)
    start = rule_of_thumb(past, capacity)
    methods = {
        "Rule of thumb": lambda: rule_of_thumb(past, capacity),
        "Cost rule": lambda: cost_rule(past, capacity, prices),
        "Tabu search": lambda: tabu_search(table, capacity, start, seed=seed),
        "Exact best": lambda: exact_best(table, capacity),
    }

    plans = []
    for name, run in methods.items():
        started = perf_counter()
        levels = run()
        seconds = perf_counter() - started
        plans.append(
            Plan(
                store,
                name,
                products,
                levels,
                daily_cost(levels, past, prices),
                daily_cost(levels, future, prices),
                seconds,
            )
        )

    return plans


def compare_all(sales: pd.DataFrame, **options) -> list[Plan]:
    return [
        plan
        for store in sorted(sales["store"].unique())
        for plan in compare_store(sales, store, **options)
    ]
