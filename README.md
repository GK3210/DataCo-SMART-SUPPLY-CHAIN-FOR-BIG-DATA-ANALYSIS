# DataCo Smart Supply Chain - Advanced Data Analytics

End-to-end analysis of 180,519 order items and 466,728 web page views: data cleaning, SQL analysis,
Python EDA, a five-page dashboard design and a written report. The analysis finds why more than half
of deliveries are late, where profit is made and lost, and how web demand compares with sales.

**Tools:** Python (pandas, matplotlib, seaborn) | SQL (PostgreSQL / MySQL) | Power BI (DAX measures and layout) | Excel / CSV

---

## Business problem
A global sports and outdoor retailer needs to understand its sales, profit and delivery performance:
- Where do revenue and profit come from?
- Why do so many orders arrive late, and what drives it?
- How do discounts, products and customers affect profit?
- Does website interest turn into sales?

## Headline results
| Metric | Result |
|---|---|
| Total sales | $36.8M across 65,752 orders and 20,652 customers (Jan 2015 - Jan 2018) |
| Total profit / margin | $3.97M / 10.8% |
| Late deliveries | 54.8% of order items |
| Loss-making items | 18.7% of items, $3.9M in losses |

## Key findings
1. **Late delivery is driven by the shipping promise, not the region.** First Class is late 95.3% of the time, Second Class 76.6%, Same Day 45.7% and Standard Class 38.1%. Each mode has almost the same late rate in every market. First Class is promised in 1 day but takes 2 on average.
2. **Sales are concentrated.** Fan Shop is 46.5% of sales. One product (Field & Stream Sportsman 16 Gun Fire Safe) is about 18.8% of sales ($6.9M). Europe and LATAM make up 57.5% of sales.
3. **Discounts cut margin, but they do not explain the losses.** Average margin falls from 12.7% (no discount) to 9.6% (16-25% discount), yet about 18-19% of items lose money at every discount level.
4. **Customers are concentrated.** The top 20% of customers produce about 50% of sales; 57% of customers order more than once. 5,991 "At risk" customers (4+ orders, inactive 6+ months) are a win-back target.
5. **Web interest does not match sales.** Each of the six departments gets 16-17% of page views, but Outdoors and Fitness make only 3.4% and 1.1% of sales against 46.5% for Fan Shop.

## Dashboard pages
The pages below were rendered in Python to match the Power BI report layout. The DAX measures and page
layout are in Appendix A of the [report](docs/DataCo_Supply_Chain_Analytics_Report.pdf).

| | |
|---|---|
| ![Executive summary](images/dashboards/page1_executive_summary.png) | ![Delivery performance](images/dashboards/page2_delivery_performance.png) |
| ![Profitability](images/dashboards/page3_profitability.png) | ![Customers and markets](images/dashboards/page4_customers_markets.png) |
| ![Web traffic](images/dashboards/page5_web_traffic.png) | |

## Data quality findings (important)
- **Structure change from October 2017.** Until September 2017 an order has about 3 items; afterwards every order has exactly 1 item and the product mix changes. Monthly sales drop while orders rise, so the late-2017 sales fall is **not** a real decline.
- **Order status is tied to payment type**, so suspected-fraud and cancellation results are an artefact until confirmed with the data owner.
- The late-delivery flag in the source data is only a label for the "Late delivery" status, not a prediction.

## What I did
| Step | Detail | File |
|---|---|---|
| 1. Cleaning | Dropped 16 empty/duplicate/masked columns, fixed 3 shifted rows, translated 100+ country names, repaired 96 coordinates and blanked 131 impossible ones, removed 3,249 duplicate log rows | `scripts/01_clean_data.py` |
| 2. SQL | Validation, KPIs, breakdowns, delivery, profitability, window-function trends, rule-based customer segments, Power BI views | `sql/dataco_analysis.sql` |
| 3. Python EDA | Distributions, correlations, delivery and discount analysis, customer segments, web logs, 13 charts | `notebooks/dataco_eda.ipynb` |
| 4. Dashboard | Five pages: executive summary, delivery, profitability, customers, web traffic | `scripts/02_build_dashboards.py` |
| 5. Report | 11-page report with findings, caveats and recommendations | `docs/` |

## Recommendations
- Reset the promised delivery days for First and Second Class, or speed up fulfilment for those modes.
- Review pricing and cost for loss-making products; cap discounts above 15% unless they raise volume.
- Reduce dependence on one product and test pricing and page content for Outdoors and Fitness.
- Run a win-back campaign for "At risk" customers.
- Confirm the October 2017 data change and the order-status pattern with the data owner.

## Repository structure
```
dataco-supply-chain-analytics/
├── README.md
├── requirements.txt
├── data/
│   ├── README.md                 data notes and download instructions
│   ├── raw/                      put the 3 raw CSVs here (not tracked)
│   └── cleaned/                  cleaned data (.csv.gz), data dictionary, cleaning log
├── scripts/
│   ├── 01_clean_data.py          raw -> cleaned data
│   └── 02_build_dashboards.py    cleaned data -> dashboard PNGs
├── sql/dataco_analysis.sql       40+ queries and 2 views
├── notebooks/                    dataco_eda.ipynb (and .py version)
├── images/                       dashboards/ and eda/ charts
└── docs/                         full report (PDF and Word)
```

## How to run
```bash
git clone https://github.com/GK3210/dataco-supply-chain-analytics.git
cd dataco-supply-chain-analytics
pip install -r requirements.txt

# optional: rebuild cleaned data from the raw files in data/raw/
python scripts/01_clean_data.py

# regenerate dashboard images
python scripts/02_build_dashboards.py

# exploratory analysis
cd notebooks && jupyter notebook dataco_eda.ipynb
```
SQL: create the tables with the DDL at the top of `sql/dataco_analysis.sql`, load the extracted CSVs, then run the queries section by section.

## Limitations and next steps
- A late-delivery prediction model (features: shipping mode, scheduled days, region, category, order time; excluding delivery status) is the natural next step.
- A sales forecast should use only the stable period before October 2017.
- The dashboard images illustrate the Power BI design; a `.pbix` file is not included.

## Author
**Gautam Kurpatwar** - Mumbai, India
[LinkedIn](https://www.linkedin.com/in/gautam-kurpatwar-98268138a) | [GitHub](https://github.com/GK3210) | gautamkur3210@gmail.com

Licensed under the MIT License.
