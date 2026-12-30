from dataclasses import dataclass
from math import isfinite

import numpy as np


@dataclass(frozen=True)
class Prices:
    """What a mistake costs per unit, per day."""

    leftover: float = 1.0  # one unit too many: storage and tied-up money
    shortage: float = 5.0  # one unit too few: a lost sale

    def __post_init__(self) -> None:
        if not all(isfinite(price) and price > 0 for price in (self.leftover, self.shortage)):
            raise ValueError("A leftover and a shortage must both cost more than zero")


def daily_cost(levels: np.ndarray, demand: np.ndarray, prices: Prices) -> float:
    """Average cost per day of filling every product up to `levels` each morning."""
    gap = levels[:, None] - demand
    cost = np.where(gap > 0, gap * prices.leftover, -gap * prices.shortage)
    return float(cost.sum(axis=0).mean())


def cost_table(demand: np.ndarray, prices: Prices) -> np.ndarray:
    """Average daily cost of every product at every stock level, 0 to the highest demand.

    With this table a search can price a change by looking up two numbers.
    """
    levels = np.arange(demand.max() + 1)
    table = np.empty((demand.shape[0], levels.size))

    for product, days in enumerate(demand):
        gap = levels[:, None] - days
        table[product] = np.where(
            gap > 0, gap * prices.leftover, -gap * prices.shortage
        ).mean(axis=1)

    return table


def table_cost(table: np.ndarray, levels: np.ndarray) -> float:
    return float(table[np.arange(levels.size), levels].sum())
