# How much stock should a store keep?

[![CI](https://github.com/youuiiiii/course-inventory-restock/actions/workflows/ci.yml/badge.svg)](https://github.com/youuiiiii/course-inventory-restock/actions/workflows/ci.yml)

A store has limited shelf space and many products. Too much of one means money sitting still. Too little means lost sales. This project plans the stock with one year of sales, then checks what the plan would have cost in the next year.

It started as my final project for a university course in December 2024: five notebooks that used tabu search. In December 2026 I rebuilt it as a small tested package and checked whether the search was any good.

![Cost per store per day against store space, for three methods](docs/results.png)

## What I found

Average cost per store per day in 2023, planned with 2022 sales. A leftover unit costs 1 and a lost sale costs 5.

| Space in the store | Rule of thumb | Tabu search | Best possible |
|---:|---:|---:|---:|
| 1,500 units | 7,893.9 | 7,870.7 | 7,871.3 |
| 3,000 units | 4,984.3 | 4,977.3 | 4,978.3 |
| 4,500 units | 4,072.6 | 3,932.5 | 3,933.0 |
| 6,000 units | 4,072.6 | 3,870.0 | 3,870.5 |

- **With little space, the method hardly matters.** Every product sells about the same here, so sharing the shelf evenly is already close to the best.
- **With enough space, planning saves about 5%.** The rule of thumb stops at average sales plus half. A lost sale costs five times a leftover, so it pays to keep more.
- **Tabu search was not needed.** It gets within 0.1% of the best plan, but adding one unit at a time finds the exact best plan in about a tenth of the time.

## The three methods

- **Rule of thumb:** average daily sales plus half, shrunk evenly if it does not fit.
- **Tabu search:** moves space between products and remembers recent moves, so it can leave a dead end.
- **Best possible:** keeps adding the unit that saves the most. Each extra unit of a product helps less than the one before, so this gives the true optimum. A test compares it with every possible plan for small stores.

## Run it

You need [uv](https://docs.astral.sh/uv/).

```bash
uv run python -m restock                 # compare the methods
uv run python -m restock --space 5000 --shortage 8 --save plan.csv
uv run pytest
```

## About the data

100 store and product pairs over 731 days, from the [Retail Store Inventory](https://www.kaggle.com/datasets/anirudhchauhan/retail-store-inventory-forecasting-dataset) dataset on Kaggle. It is generated data, not a real shop. Things I noticed while rebuilding:

- **The forecast column was broken.** The Excel copy I used in 2024 had lost its decimal points, so a forecast of 135.47 became 13547. My first version planned for a hundred times too much. This version only uses the units that were sold.
- **There is no pattern to learn.** Sales on one day say nothing about the next, and weather, season, discounts and holidays make almost no difference. That is why there is no forecasting model here.
- **Sales are not the same as demand.** A product never sells more than its stock, so days that sold out look quieter than they were.

The model also assumes that deliveries arrive every morning and that leftovers keep until the next day.
