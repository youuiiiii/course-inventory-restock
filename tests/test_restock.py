from itertools import product

import numpy as np
import pytest

from restock.compare import compare_store
from restock.cost import Prices, cost_table, daily_cost, table_cost
from restock.data import load_sales
from restock.methods import best_possible, rule_of_thumb, tabu_search

PRICES = Prices(leftover=1, shortage=5)


@pytest.fixture(scope="module")
def sales():
    return load_sales()


def small_store(seed: int) -> np.ndarray:
    return np.random.default_rng(seed).integers(0, 7, size=(3, 30))


def test_cost_of_one_day_by_hand():
    demand = np.array([[10], [4]])
    # Two units short of the first product, three left over of the second.
    assert daily_cost(np.array([8, 7]), demand, PRICES) == 2 * 5 + 3 * 1


def test_the_table_gives_the_same_cost():
    demand = small_store(1)
    levels = np.array([2, 5, 3])
    assert table_cost(cost_table(demand, PRICES), levels) == pytest.approx(
        daily_cost(levels, demand, PRICES)
    )


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("capacity", [0, 4, 9, 18])
def test_best_possible_matches_trying_every_plan(seed, capacity):
    table = cost_table(small_store(seed), PRICES)
    every_plan = (
        np.array(levels)
        for levels in product(range(table.shape[1]), repeat=3)
        if sum(levels) <= capacity
    )
    cheapest = min(table_cost(table, levels) for levels in every_plan)
    levels = best_possible(table, capacity)

    assert levels.sum() <= capacity
    assert table_cost(table, levels) == pytest.approx(cheapest)


@pytest.mark.parametrize("capacity", [2000, 5000])
def test_tabu_search_stays_within_space_and_close_to_the_best(sales, capacity):
    for plans in (compare_store(sales, store, capacity=capacity) for store in ("S001", "S003")):
        cost = {plan.method: plan.cost_planned for plan in plans}

        assert all(plan.levels.sum() <= capacity for plan in plans)
        assert cost["Best possible"] <= cost["Tabu search"] + 1e-6
        assert cost["Tabu search"] <= cost["Rule of thumb"]
        assert cost["Tabu search"] <= cost["Best possible"] * 1.002


def test_the_same_seed_gives_the_same_plan():
    table = cost_table(small_store(3), PRICES)
    start = np.array([1, 1, 1])
    first, second = (tabu_search(table, 8, start, seed=5) for _ in range(2))
    assert (first == second).all()


def test_rule_of_thumb_fits_the_shelf():
    assert rule_of_thumb(np.full((4, 10), 100), capacity=200).tolist() == [50] * 4


def test_dataset_is_complete(sales):
    assert sales.groupby(["store", "product"]).size().eq(731).all()
