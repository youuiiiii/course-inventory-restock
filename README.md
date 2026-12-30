# How much stock should a store keep?

[![CI](https://github.com/youuiiiii/course-inventory-restock/actions/workflows/ci.yml/badge.svg)](https://github.com/youuiiiii/course-inventory-restock/actions/workflows/ci.yml)

A store has limited shelf space and many products. Too much of one means money sitting still. Too little means lost sales. This project plans the stock with one year of sales, then checks what the plan would have cost in the next year.

It started as my final project for a university course in December 2024: five notebooks that used tabu search. In December 2026 I rebuilt it as a small tested package and checked whether the search was any good.

![Cost per store per day against store space, for three methods](docs/results.png)

## What I found

- **With little space, no method is better.** Up to about 4,000 units, the four plans cost within 0.2% of each other. Every product in this data sells about the same.
- **With enough space, one simple rule is enough.** The rule of thumb stops too early, because it does not look at prices. A rule that does look at them costs within 0.1% of the exact best plan, with one line of arithmetic.
- **Tabu search was not needed.** It comes close to the exact best plan, but the exact method finds that plan in about a tenth of the time, and the simple rule in less than that.

Average cost per store per day in 2023, planned with 2022 sales. A leftover unit costs 1 and a lost sale costs 5.

| Space in the store | Rule of thumb | Cost rule | Tabu search | Exact best for 2022 |
|---:|---:|---:|---:|---:|
| 1,500 units | 7,866 | 7,868 | 7,872 | 7,871 |
| 3,000 units | 4,972 | 4,976 | 4,977 | 4,978 |
| 4,500 units | 4,068 | 3,934 | 3,934 | 3,933 |
| 6,000 units | 4,068 | 3,871 | 3,871 | 3,871 |

"Exact best" is only the best for the year it was made with. On 2023 a simpler plan can be a little cheaper by luck. The same plans, on 2022 itself:

| Space in the store | Rule of thumb | Cost rule | Tabu search | Exact best for 2022 |
|---:|---:|---:|---:|---:|
| 1,500 units | 7,889 | 7,891 | 7,887 | 7,886 |
| 3,000 units | 4,981 | 4,984 | 4,977 | 4,976 |
| 4,500 units | 4,061 | 3,919 | 3,916 | 3,916 |
| 6,000 units | 4,061 | 3,850 | 3,851 | 3,850 |

What you save against the rule of thumb in 2023: the average of the five stores, with the lowest and the highest store. The more a lost sale costs, the more it pays to plan with prices.

| A lost sale costs | Space in the store | Cost rule | Exact best for 2022 |
|---:|---:|---:|---:|
| 2 | 1,500 units | 0.0% (-0.1 to 0.0) | -0.1% (-0.1 to 0.0) |
| 2 | 3,000 units | -0.1% (-0.2 to 0.0) | -0.1% (-0.2 to -0.1) |
| 2 | 4,500 units | 4.1% (3.6 to 4.9) | 4.1% (3.6 to 4.9) |
| 2 | 6,000 units | 4.1% (3.6 to 4.9) | 4.1% (3.6 to 4.9) |
| 5 | 1,500 units | 0.0% (-0.1 to 0.0) | -0.1% (-0.1 to 0.0) |
| 5 | 3,000 units | -0.1% (-0.2 to 0.0) | -0.1% (-0.2 to -0.1) |
| 5 | 4,500 units | 3.3% (2.7 to 4.0) | 3.3% (2.5 to 4.1) |
| 5 | 6,000 units | 4.9% (4.5 to 5.5) | 4.9% (4.5 to 5.5) |
| 10 | 1,500 units | 0.0% (0.0 to 0.0) | -0.1% (-0.1 to 0.0) |
| 10 | 3,000 units | 0.0% (0.0 to 0.1) | -0.1% (-0.2 to -0.1) |
| 10 | 4,500 units | 9.4% (7.9 to 11.1) | 9.2% (7.5 to 10.8) |
| 10 | 6,000 units | 25.2% (23.9 to 26.6) | 25.2% (23.9 to 26.6) |

An earlier version of this page said that planning also wins with little space. That came from my rounding: the rule of thumb left about ten units of shelf empty. It is repaired.

## The four methods

- **Rule of thumb:** average daily sales plus half.
- **Cost rule:** enough stock for most days. If a lost sale costs five times a leftover, that is five out of six days. This is known as the newsvendor rule.
- **Tabu search:** moves space between products and remembers recent moves, so it can leave a dead end.
- **Exact best:** keeps adding the unit that saves the most. Each extra unit of a product helps less than the one before, so this gives the true optimum. A test compares it with every possible plan for small stores.

The two rules are shrunk evenly if they do not fit.

## Run it

You need [uv](https://docs.astral.sh/uv/).

```bash
uv run python -m restock                 # compare the methods
uv run python -m restock --space 5000 --shortage 8 --save plan.csv
uv run pytest
uv run python docs/make_results.py       # make the tables and the chart on this page
```

A test compares the tables on this page with the code.

## About the data

100 store and product pairs over 731 days, from the [Retail Store Inventory](https://www.kaggle.com/datasets/anirudhchauhan/retail-store-inventory-forecasting-dataset) dataset on Kaggle (CC0, public domain). It is generated data, not a real shop. [`data/prepare.py`](data/prepare.py) makes the CSV from the original file. Things I noticed, each checked by a test:

- **There is no pattern to learn.** Sales on one day say nothing about the next. Weather, season, discounts and holidays change the average by less than 3 units on 136. That is why there is no forecasting model here.
- **Sales are not the same as demand.** A product never sells more than its stock, and days with more stock have more sales (correlation 0.59). What customers wanted on top of that is not in the data, so real demand can be higher than planned here.

My first version also used the forecast column. The Excel copy had lost its decimal points, so 135.47 became 13547. This version only uses the units that were sold.

The model also assumes that deliveries arrive every morning and that leftovers keep until the next day.
