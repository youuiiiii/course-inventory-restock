"""Four ways to share a store's shelf space between its products."""

import heapq

import numpy as np

from .cost import Prices, table_cost


def fit(wanted: np.ndarray, capacity: int) -> np.ndarray:
    """Shrink a plan evenly when the shelf is too small, and round it to whole units.

    Rounding everything down would leave shelf space empty. The units that are
    left go to the products that lost the largest part.
    """
    wanted = wanted * min(1.0, capacity / max(wanted.sum(), 1))
    levels = np.floor(wanted).astype(int)
    spare = round(wanted.sum()) - levels.sum()
    levels[np.argsort(levels - wanted, kind="stable")[:spare]] += 1
    return levels


def rule_of_thumb(demand: np.ndarray, capacity: int) -> np.ndarray:
    """Average sales plus half."""
    return fit(demand.mean(axis=1) * 1.5, capacity)


def cost_rule(demand: np.ndarray, capacity: int, prices: Prices) -> np.ndarray:
    """Enough for most days. How many days follows from the two prices.

    If a lost sale costs five times a leftover, it pays to have enough on five
    out of six days. With enough space this is the best plan for every product.
    """
    enough = prices.shortage / (prices.shortage + prices.leftover)
    return fit(np.quantile(demand, enough, axis=1, method="inverted_cdf"), capacity)


def exact_best(table: np.ndarray, capacity: int) -> np.ndarray:
    """The cheapest plan for the days it was given, found one unit at a time.

    Each extra unit of a product saves no more than the unit before it, so
    always adding the unit that saves the most gives the true optimum. That
    makes this the yardstick for the search below.
    """
    levels = np.zeros(table.shape[0], dtype=int)
    top = table.shape[1] - 1
    savings = [(table[p, 1] - table[p, 0], p) for p in range(levels.size) if top > 0]
    heapq.heapify(savings)

    for _ in range(capacity):
        if not savings or savings[0][0] >= 0:
            break  # one more unit of anything would only add cost

        _, product = heapq.heappop(savings)
        levels[product] += 1
        level = levels[product]
        if level < top:
            heapq.heappush(savings, (table[product, level + 1] - table[product, level], product))

    return levels


def tabu_search(
    table: np.ndarray,
    capacity: int,
    start: np.ndarray,
    *,
    seed: int = 0,
    iterations: int = 3000,
    tenure: int = 12,
    patience: int = 600,
    largest_step: int = 32,
) -> np.ndarray:
    """Improve a plan by moving shelf space from one product to another.

    Every step takes the best allowed move, even if it makes the plan worse,
    so the search can leave a dead end. A move may not be undone for `tenure`
    steps unless it gives the best plan so far.
    """
    rng = np.random.default_rng(seed)
    products, top = table.shape[0], table.shape[1] - 1
    levels = np.clip(start, 0, top).astype(int)
    index = np.arange(products)

    best, best_cost = levels.copy(), table_cost(table, levels)
    cost = best_cost
    blocked_until = {"up": np.zeros(products, int), "down": np.zeros(products, int)}
    last_gain = 0

    for step in range(1, iterations + 1):
        size = int(2 ** rng.integers(0, int(np.log2(largest_step)) + 1))
        now = table[index, levels]
        up = np.where(levels + size <= top, table[index, np.minimum(levels + size, top)] - now, np.inf)
        down = np.where(levels - size >= 0, table[index, np.maximum(levels - size, 0)] - now, np.inf)

        # Rows give up space, columns receive it. The extra row and column mean
        # "take it from the free space" and "leave the space empty".
        change = np.append(down, 0.0)[:, None] + np.append(up, 0.0)[None, :]
        np.fill_diagonal(change, np.inf)
        if capacity - levels.sum() < size:
            change[products, :] = np.inf

        is_blocked = (
            np.append(blocked_until["down"], 0)[:, None] >= step
        ) | (np.append(blocked_until["up"], 0)[None, :] >= step)
        change[is_blocked & (cost + change >= best_cost - 1e-9)] = np.inf

        giver, taker = np.unravel_index(np.argmin(change), change.shape)
        if not np.isfinite(change[giver, taker]):
            continue

        cost += change[giver, taker]
        if giver < products:
            levels[giver] -= size
            blocked_until["up"][giver] = step + tenure
        if taker < products:
            levels[taker] += size
            blocked_until["down"][taker] = step + tenure

        if cost < best_cost - 1e-9:
            best, best_cost, last_gain = levels.copy(), cost, step
        elif step - last_gain > patience:
            break

    return best
