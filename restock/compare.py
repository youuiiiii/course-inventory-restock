"""Plan on one year of sales, then see what each plan would have cost in the next."""

from dataclasses import dataclass
from time import perf_counter

import numpy as np
import pandas as pd

from .cost import Prices, cost_table, daily_cost
from .data import demand_matrix
from .methods import best_possible, rule_of_thumb, tabu_search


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
    products, past = demand_matrix(sales, store, plan_year)
    same_products, future = demand_matrix(sales, store, test_year)
    if products != same_products:
        raise ValueError(f"{store} sells different products in {test_year}")

    table = cost_table(past, prices)
    simple = rule_of_thumb(past, capacity)
    methods = {
        "Rule of thumb": lambda: simple,
        "Tabu search": lambda: tabu_search(table, capacity, simple, seed=seed),
        "Best possible": lambda: best_possible(table, capacity),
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
