import sys
from itertools import product
from pathlib import Path

import numpy as np
import pytest
from make_results import cost_rows, saving_rows

from restock.__main__ import main
from restock.compare import compare_store
from restock.cost import Prices, cost_table, daily_cost, table_cost
from restock.data import demand_matrix, load_sales
from restock.methods import cost_rule, exact_best, rule_of_thumb, tabu_search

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
def test_exact_best_matches_trying_every_plan(seed, capacity):
    table = cost_table(small_store(seed), PRICES)
    every_plan = (
        np.array(levels)
        for levels in product(range(table.shape[1]), repeat=3)
        if sum(levels) <= capacity
    )
    cheapest = min(table_cost(table, levels) for levels in every_plan)
    levels = exact_best(table, capacity)

    assert levels.sum() <= capacity
    assert table_cost(table, levels) == pytest.approx(cheapest)


@pytest.mark.parametrize("capacity", [2000, 5000])
def test_tabu_search_stays_within_space_and_close_to_the_best(sales, capacity):
    for plans in (compare_store(sales, store, capacity=capacity) for store in ("S001", "S003")):
        cost = {plan.method: plan.cost_planned for plan in plans}

        assert all(plan.levels.sum() <= capacity for plan in plans)
        assert cost["Exact best"] <= min(cost.values()) + 1e-6
        assert cost["Tabu search"] <= cost["Rule of thumb"]
        assert cost["Tabu search"] <= cost["Exact best"] * 1.002


def test_the_same_seed_gives_the_same_plan():
    table = cost_table(small_store(3), PRICES)
    start = np.array([1, 1, 1])
    first, second = (tabu_search(table, 8, start, seed=5) for _ in range(2))
    assert (first == second).all()


def test_rule_of_thumb_fits_the_shelf():
    assert rule_of_thumb(np.full((4, 10), 100), capacity=200).tolist() == [50] * 4


@pytest.mark.parametrize("capacity", [1000, 1501, 3999])
def test_rules_do_not_leave_space_empty_by_rounding(sales, capacity):
    _, demand = demand_matrix(sales, "S001", 2022)

    assert rule_of_thumb(demand, capacity).sum() == capacity
    assert cost_rule(demand, capacity, PRICES).sum() == capacity


def test_cost_rule_is_the_exact_best_when_everything_fits(sales):
    _, demand = demand_matrix(sales, "S001", 2022)
    table = cost_table(demand, PRICES)

    assert table_cost(table, cost_rule(demand, 10_000, PRICES)) == pytest.approx(
        table_cost(table, exact_best(table, 10_000))
    )


@pytest.mark.parametrize(
    "arguments",
    [
        ["--space", "-1000"],
        ["--space", "0"],
        ["--leftover", "-1"],
        ["--shortage", "0"],
        ["--data", "no-such-file.csv"],
    ],
)
def test_impossible_input_is_refused(arguments, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["restock", *arguments])

    with pytest.raises(SystemExit) as stop:
        main()

    assert stop.value.code == 2
    assert capsys.readouterr().out == ""


def test_a_day_that_is_missing_for_the_whole_store_is_noticed(sales):
    with pytest.raises(ValueError, match="missing days"):
        demand_matrix(sales[sales["date"] != "2022-05-04"], "S001", 2022)


def test_readme_shows_the_current_results(sales):
    readme = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")

    for row in [*cost_rows(sales, "2023"), *cost_rows(sales, "2022"), *saving_rows(sales)]:
        assert row in readme


# What the README says about the data.


def test_dataset_is_complete(sales):
    assert sales.groupby(["store", "product"]).size().eq(731).all()


def test_sales_never_pass_the_stock(sales):
    assert (sales["units_sold"] <= sales["stock"]).all()
    assert (sales["units_sold"] == sales["stock"]).mean() == pytest.approx(0.005, abs=0.0005)
    assert sales["units_sold"].corr(sales["stock"]) == pytest.approx(0.59, abs=0.005)


def test_sales_have_no_pattern(sales):
    series = sales.sort_values("date").groupby(["store", "product"])["units_sold"]
    assert abs(series.apply(lambda days: days.autocorr()).mean()) < 0.01

    for column in ("weather", "season", "discount", "holiday"):
        averages = sales.groupby(column)["units_sold"].mean()
        assert averages.max() - averages.min() < 3
