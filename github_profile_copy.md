# GitHub, Resume and LinkedIn copy - DataCo project

## 1. Repository settings (GitHub)
- **Repo name:** `dataco-supply-chain-analytics`
- **Description (about box):** End-to-end analysis of 180K supply chain orders: data cleaning, SQL, Python EDA, dashboard design and report. Finds why 55% of deliveries are late.
- **Topics:** `data-analysis` `sql` `python` `pandas` `power-bi` `supply-chain` `eda` `data-visualization` `kpi-dashboard` `portfolio-project`
- **Pin** this repo and the profile repo on your GitHub profile.

## 2. Upload steps
1. Create a new public repo named `dataco-supply-chain-analytics` (no README, since one is included).
2. Upload the contents of the `dataco-supply-chain-analytics` folder (drag and drop works; the two data files are 15 MB and 7 MB, within GitHub's limits).
3. Create a second repo named exactly `GK3210` (your username) and upload `GK3210-profile-repo/README.md` to it. It appears on your profile page.
4. In the profile README, add links to your HR Data Analytics and Care Transition repos.

## 3. Resume bullets

### MIS Executive version
**DataCo Smart Supply Chain Analytics** | SQL, Python, Excel, Power BI | github.com/GK3210
- Cleaned and validated 180K order records and 467K web-log rows, fixing shifted fields, duplicate columns and invalid coordinates, with a documented log of every change.
- Built KPI reporting (sales, profit, margin, late-delivery %, loss-making %) with SQL queries and window functions; found that 54.8% of deliveries were late, driven by First Class (95%) and Second Class (77%) shipping promises.
- Designed a five-page KPI dashboard layout with DAX measures covering sales, delivery, profitability, customers and web traffic.
- Wrote an 11-page report with findings, data-quality caveats and recommendations for management.

### Data Analyst version
**DataCo Smart Supply Chain Analytics** | Python, SQL, Power BI | github.com/GK3210
- Performed EDA on 180K order items ($36.8M sales) using pandas and seaborn, covering delivery, discount, customer and web-traffic analysis.
- Identified that late-delivery rates depend on shipping mode (95% vs 38%) and not on region, and that discounts cut margin from 12.7% to 9.6% without explaining the 18.7% of loss-making items.
- Found a structural break in the data (single-item orders from Oct 2017) and flagged it to prevent a false "sales decline" conclusion.
- Segmented 20,652 customers with recency, frequency and monetary rules; the top 20% generate about 50% of sales and 5,991 "at risk" customers were flagged for win-back.
- Wrote 40+ SQL queries (CTEs, window functions, pivots) and a reproducible Python pipeline.

> Add "Built a five-page Power BI dashboard" only after you have built the report in Power BI Desktop. The images in this project are a design rendered in Python, so describe the work as dashboard design until the .pbix exists.

## 4. LinkedIn project entry
**Title:** DataCo Smart Supply Chain - Advanced Data Analytics
**Description:** Analysed 180K order items and 467K web page views to find why 55% of deliveries arrive late and where profit is lost. Cleaned the data, wrote SQL analysis, ran Python EDA, designed a five-page dashboard and wrote a recommendations report. Key findings: late delivery depends on shipping mode (First Class 95% late vs Standard 38%), discounts cut margin by about 3 points, and web interest does not match sales for Outdoors and Fitness. Also flagged data-quality issues that distort the late-2017 sales trend.
**Skills to tag:** SQL, Python, pandas, Power BI, Data Analysis, Data Cleaning, Exploratory Data Analysis, KPI Reporting
**Link:** https://github.com/GK3210/dataco-supply-chain-analytics

## 5. LinkedIn post (optional)
Just finished an end-to-end analytics project on a supply chain dataset (180K orders, 467K web logs).

Biggest finding: 55% of deliveries are late, and it's not about location. First Class shipping is late 95% of the time because it's promised in 1 day but takes about 2. Standard Class is late 38%.

Other takeaways:
- Discounts cut margin from 12.7% to 9.6%, but 18-19% of items lose money at every discount level
- One product makes about 19% of all sales
- Outdoors and Fitness get as many page views as Fan Shop but far fewer sales

I also caught a data quirk: orders switch to single-item from Oct 2017, which makes sales look like they collapse when they don't. Checking data quality before trusting a trend mattered more than any chart.

Built with Python, SQL and a Power BI dashboard design. Full code and report on GitHub: [link]

#DataAnalytics #SQL #Python #PowerBI #SupplyChain

## 6. Interview talking points
- **Hardest part:** spotting that the late-2017 drop was a change in data structure (1 item per order), not a business decline.
- **Main insight:** late delivery is a promise problem, not a regional one: every mode has the same late rate in every market.
- **What I'd do next:** build a late-delivery prediction model without delivery status (to avoid leakage) and forecast sales only on the stable period.
- **What I'd question:** order status maps one-to-one to payment type, which looks generated, so I would not report fraud rates until the owner confirms it.
