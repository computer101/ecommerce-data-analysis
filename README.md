# Late deliveries and lost customers: an analysis of 100K Olist orders

**Late orders average 2.27 stars, on-time orders 4.29. And 97% of customers had only one delivered order.** This project uses SQL and Python to find out where a Brazilian online marketplace disappoints its customers, and what to do about it.

![Average rating falls from 4.29 for on-time orders to 1.70 for orders 8 or more days late](outputs/charts/2_rating_by_lateness.png)

**Tools:** SQL (DuckDB), Python (pandas, matplotlib), Excel

## The problem

Olist connects small sellers with customers across Brazil. Monthly revenue grew from R$ 112K in January 2017 to a peak of R$ 988K in November 2017, then levelled off in 2018. With growth slowing, keeping customers happy and bringing them back matters more. Is the marketplace doing that?

## What I found

1. **Late delivery goes hand in hand with bad reviews.** 6.8% of delivered orders arrived after the promised date. 62.4% of those got 1 or 2 stars, against 9.3% of on-time orders. The rating falls at every step: 4.29 on time, 3.29 at 1–3 days late, 2.10 at 4–7 days and 1.70 after that.
2. **Lateness is concentrated in certain states.** The highest rates are in Maranhão (17.5%), Ceará (13.8%) and Bahia (12.1%). Rio de Janeiro has the same rate as Bahia but far more orders: about 1,500 of the 6,532 late deliveries.
3. **Almost nobody buys twice.** Only 3.0% of customers had more than one delivered order, so revenue depends on constantly finding new customers.

Orders that were both late and rated 1–2 stars were worth **R$ 619K, or 4.7% of revenue**. That money was already earned. What is at risk is those customers' next purchase.

![Late delivery rate in the 10 worst states, led by Maranhão at 17.5%](outputs/charts/3_late_by_state.png)

## What I recommend

1. **Fix delivery in Rio de Janeiro first, then in Bahia, Ceará and Maranhão.** Rio has the most late orders of the four, and the others have the highest rates. Review the carriers and routes there, and give more realistic delivery dates until they improve.
2. **Warn customers before an order is late.** Ratings drop by a full star within the first three days, so an apology a week later comes too late. Send a message with a new date as soon as an order falls behind.
3. **Launch a second-purchase campaign.** Offer first-time customers a reason to return after an on-time delivery, when they are most satisfied.

## How I would check that it worked

An A/B test of the early warning (recommendation 2):

- **Who:** orders that fall behind their promised date, split at random. Half get the message, half get today's service.
- **Main measure:** the share of 1–2 star reviews, now 62.4% for late orders.
- **Size:** about 380 reviewed orders per group are enough to detect a drop of 10 percentage points (5% significance, 80% power). At 2018 volumes, that takes roughly two months.
- **Also watch:** how many customers cancel or contact support, in case the message causes worry.

The second-purchase campaign can be tested in the same way, using the share of customers who order again within 90 days.

## Data caveats

- **Linked, not proven.** The data shows that late orders get worse reviews, not that lateness is the only cause. About two thirds of all 1–2 star reviews are for orders that arrived on time, so other problems matter too.
- **What "late" means.** An order is late if it arrived on a later calendar day than promised. Delivered orders with a missing or impossible date (196) are left out of the delivery figures.
- **What "revenue" means.** Item prices without freight, for delivered orders only.
- **Repeat rate.** Customers who joined near the end of the data had little time to return, so the true rate is probably somewhat higher.
- **No carrier names.** The data shows where deliveries are late, but not which carrier was responsible.
- **Age.** The orders are from September 2016 to October 2018. Trends use January 2017 to August 2018, because the other months are nearly empty.

## Where each number comes from

| Number | Value | Query |
|---|---|---|
| Late deliveries | 6.8% | [q2a_late_overall](sql/q2a_late_overall.sql) |
| Average rating, on time → late | 4.29 → 2.27 | [q3a_late_vs_review](sql/q3a_late_vs_review.sql) |
| Rating by days late | 4.29 → 3.29 → 2.10 → 1.70 | [q3b_days_late_vs_review](sql/q3b_days_late_vs_review.sql) |
| Three highest late rates | MA 17.5%, CE 13.8%, BA 12.1% | [q2b_late_by_state](sql/q2b_late_by_state.sql) |
| Repeat rate | 3.0% | [q4_repeat_customers](sql/q4_repeat_customers.sql) |
| Revenue from the top 5 categories | 39.8% | [q1b_top_categories](sql/q1b_top_categories.sql) |
| Revenue from late, badly rated orders | R$ 619K (4.7%) | [q6_revenue_at_risk](sql/q6_revenue_at_risk.sql) |
| Monthly revenue | R$ 112K → R$ 839K | [q1a_revenue_trend](sql/q1a_revenue_trend.sql) |
| Orders paid mainly by credit card | 75.4% | [q5_payments](sql/q5_payments.sql) |

All results are also in [one Excel workbook](outputs/olist_analysis.xlsx).

## How it works

```
9 CSV files → check and clean (Python) → DuckDB → 9 SQL queries → Excel, CSV and charts
```

| Path | What it does |
|---|---|
| [scripts/data_prep.py](scripts/data_prep.py) | Checks and cleans the nine files, and stops if a key, format or link between tables is broken |
| [scripts/load_duckdb.py](scripts/load_duckdb.py) | Saves the clean tables to a DuckDB database |
| [sql/](sql/) | Nine business questions, one per file |
| [scripts/03_run_queries.py](scripts/03_run_queries.py) | Runs every query and saves the results |
| [notebooks/04_charts.ipynb](notebooks/04_charts.ipynb) | Draws the charts |
| [notebooks/data_pipeline.ipynb](notebooks/data_pipeline.ipynb) | The cleaning step by step, with its quality report |

## Run it yourself

1. Download the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and put the nine CSV files in `data/`.
2. Install the libraries:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Build the database and run the queries:

   ```bash
   python scripts/load_duckdb.py
   python scripts/03_run_queries.py
   ```

4. Open `notebooks/04_charts.ipynb` and run all cells to draw the charts.
