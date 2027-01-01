# %% [markdown]
# # DataCo Smart Supply Chain - Exploratory Data Analysis
# **Data:** `DataCo_cleaned.csv` (order items) and `access_logs_cleaned.csv` (web traffic)
# **Goal:** understand sales, profit, delivery performance, customers, fraud and web demand.
# Run from the `notebooks/` folder; `DATA_DIR` points to the cleaned data in `../data/cleaned`.

# %%
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

DATA_DIR = "../data/cleaned"   # run this notebook from the notebooks/ folder
CHART_DIR = "../images/eda"    # charts are saved here
os.makedirs(CHART_DIR, exist_ok=True)

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams.update({"figure.dpi": 110, "axes.titlesize": 12, "axes.titleweight": "bold"})
pd.options.display.float_format = "{:,.2f}".format

def save(name):
    plt.tight_layout()
    plt.savefig(f"{CHART_DIR}/{name}.png", bbox_inches="tight")
    plt.show()

# %% [markdown]
# ## 1. Load and inspect

# %%
df = pd.read_csv(f"{DATA_DIR}/DataCo_cleaned.csv.gz", parse_dates=["order_date", "shipping_date"])
logs = pd.read_csv(f"{DATA_DIR}/access_logs_cleaned.csv.gz", parse_dates=["visit_datetime"])

print("Orders:", df.shape, "| Web logs:", logs.shape)
print("Date range:", df.order_date.min(), "->", df.order_date.max())
print("Unique orders:", df.order_id.nunique(), "| customers:", df.customer_id.nunique(),
      "| products:", df.product_card_id.nunique())
df.head()

# %%
df.info()

# %%
# Missing values (only lat/long are expected to have gaps after cleaning)
missing = df.isna().sum()
print(missing[missing > 0])
print("Duplicate order items:", df.order_item_id.duplicated().sum())

# %%
df.describe().T

# %% [markdown]
# ## 2. Headline KPIs

# %%
total_sales = df.sales_amount.sum()
total_profit = df.profit_per_order.sum()
kpis = {
    "Orders": df.order_id.nunique(),
    "Total sales": total_sales,
    "Total profit": total_profit,
    "Profit margin %": total_profit / total_sales * 100,
    "Avg order value": total_sales / df.order_id.nunique(),
    "Late delivery %": df.is_late.mean() * 100,
    "Loss-making items %": df.is_loss_making.mean() * 100,
    "Fraud / cancelled %": df.is_fraud_or_cancelled.mean() * 100,
}
pd.Series(kpis).to_frame("value")

# %% [markdown]
# ## 3. Distributions (univariate)

# %%
fig, axes = plt.subplots(2, 3, figsize=(15, 8))
for ax, col in zip(axes.ravel(), ["sales_amount", "profit_per_order", "profit_margin_pct",
                                  "order_item_discount_rate", "order_item_quantity", "shipping_delay_days"]):
    sns.histplot(df[col].dropna(), bins=40, ax=ax, color="#4C72B0")
    ax.set_title(col.replace("_", " ").title())
    ax.set_xlabel("")
save("01_distributions")

# %%
# Outlier check with IQR rule
def iqr_outliers(s):
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    return ((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum()

pd.DataFrame({c: {"outliers": iqr_outliers(df[c]), "pct": iqr_outliers(df[c]) / len(df) * 100}
              for c in ["sales_amount", "profit_per_order", "profit_margin_pct"]}).T

# %% [markdown]
# ## 4. Sales and profit by dimension

# %%
def breakdown(col, top=None):
    g = (df.groupby(col)
           .agg(sales=("sales_amount", "sum"), profit=("profit_per_order", "sum"),
                items=("order_item_id", "count"), late_pct=("is_late", lambda s: s.mean() * 100))
           .assign(margin_pct=lambda t: t.profit / t.sales * 100)
           .sort_values("sales", ascending=False))
    return g.head(top) if top else g

breakdown("market")

# %%
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
m = breakdown("market")
m["sales"].plot.bar(ax=axes[0], color="#4C72B0"); axes[0].set_title("Sales by Market")
m["profit"].plot.bar(ax=axes[1], color="#55A868"); axes[1].set_title("Profit by Market")
for a in axes: a.set_xlabel(""); a.tick_params(axis="x", rotation=0)
save("02_market")

# %%
fig, axes = plt.subplots(1, 2, figsize=(15, 6))
breakdown("department_name")["sales"].sort_values().plot.barh(ax=axes[0], color="#4C72B0")
axes[0].set_title("Sales by Department")
breakdown("category_name", 10)["profit"].sort_values().plot.barh(ax=axes[1], color="#55A868")
axes[1].set_title("Top 10 Categories by Profit")
for a in axes: a.set_ylabel("")
save("03_department_category")

# %%
top_countries = breakdown("order_country", 10)
top_countries

# %%
breakdown("customer_segment")

# %%
# Top and bottom products by profit
prod = df.groupby("product_name").profit_per_order.sum().sort_values()
fig, axes = plt.subplots(1, 2, figsize=(15, 5))
prod.tail(10).plot.barh(ax=axes[0], color="#55A868"); axes[0].set_title("Top 10 Products by Profit")
prod.head(10).plot.barh(ax=axes[1], color="#C44E52"); axes[1].set_title("Bottom 10 Products by Profit")
for a in axes: a.set_ylabel("")
save("04_products")

# %% [markdown]
# ## 5. Delivery performance

# %%
status = df.delivery_status.value_counts(normalize=True) * 100
print(status.round(2))

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
status.plot.pie(ax=axes[0], autopct="%.1f%%", startangle=90, ylabel="")
axes[0].set_title("Delivery Status")
ship = (df.groupby("shipping_mode")
          .agg(late_pct=("is_late", lambda s: s.mean() * 100),
               avg_scheduled=("days_shipping_scheduled", "mean"),
               avg_real=("days_shipping_real", "mean"))
          .sort_values("late_pct", ascending=False))
ship["late_pct"].plot.bar(ax=axes[1], color="#C44E52")
axes[1].set_title("Late Delivery % by Shipping Mode"); axes[1].set_xlabel(""); axes[1].tick_params(axis="x", rotation=0)
save("05_delivery")
ship

# %%
# Heatmap: late % by market x shipping mode
pivot = df.pivot_table(index="market", columns="shipping_mode", values="is_late", aggfunc="mean") * 100
plt.figure(figsize=(8, 4.5))
sns.heatmap(pivot, annot=True, fmt=".1f", cmap="Reds", cbar_kws={"label": "Late %"})
plt.title("Late Delivery % - Market x Shipping Mode"); plt.xlabel(""); plt.ylabel("")
save("06_late_heatmap")

# %%
# Scheduled vs real days
pd.crosstab(df.days_shipping_scheduled, df.days_shipping_real)

# %%
# Late delivery rate by region (worst 10)
(df.groupby("order_region").is_late.mean().mul(100).sort_values(ascending=False).head(10).round(2))

# %% [markdown]
# ## 6. Profitability and discounts

# %%
df["discount_band"] = pd.cut(df.order_item_discount_rate, [-0.01, 0, 0.05, 0.10, 0.15, 0.25],
                             labels=["0%", "1-5%", "6-10%", "11-15%", "16-25%"])
disc = df.groupby("discount_band", observed=True).agg(
    items=("order_item_id", "count"),
    avg_margin=("profit_margin_pct", "mean"),
    loss_pct=("is_loss_making", lambda s: s.mean() * 100))
print(disc)

fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
disc["avg_margin"].plot.bar(ax=axes[0], color="#4C72B0"); axes[0].set_title("Average Margin % by Discount Band")
disc["loss_pct"].plot.bar(ax=axes[1], color="#C44E52"); axes[1].set_title("Loss-making Items % by Discount Band")
for a in axes: a.set_xlabel(""); a.tick_params(axis="x", rotation=0)
save("07_discount")

# %%
loss = (df[df.is_loss_making == 1].groupby("category_name")
          .profit_per_order.agg(["count", "sum"]).sort_values("sum").head(10)
          .rename(columns={"count": "loss_items", "sum": "total_loss"}))
loss

# %% [markdown]
# ## 7. Time trends

# %%
monthly = (df.groupby("order_year_month")
             .agg(sales=("sales_amount", "sum"), profit=("profit_per_order", "sum"),
                  late_pct=("is_late", lambda s: s.mean() * 100))
             .reset_index())
monthly["sales_3m_avg"] = monthly.sales.rolling(3).mean()

fig, ax = plt.subplots(figsize=(14, 4.5))
ax.plot(monthly.order_year_month, monthly.sales, label="Monthly sales", color="#4C72B0")
ax.plot(monthly.order_year_month, monthly.sales_3m_avg, label="3-month average", color="#DD8452", lw=2.5)
ax.set_title("Monthly Sales Trend"); ax.legend()
ax.set_xticks(range(0, len(monthly), 3)); ax.set_xticklabels(monthly.order_year_month[::3], rotation=45)
save("08_monthly_sales")

# %%
yearly = df.groupby("order_year").agg(sales=("sales_amount", "sum"), profit=("profit_per_order", "sum"))
yearly["yoy_growth_pct"] = yearly.sales.pct_change() * 100
yearly  # note: 2018 contains January only

# %%
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
seas = df.groupby("order_month").sales_amount.sum()
seas.plot.bar(ax=axes[0], color="#4C72B0"); axes[0].set_title("Sales by Calendar Month")
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
df.groupby("order_weekday").order_id.nunique().reindex(order).plot.bar(ax=axes[1], color="#55A868")
axes[1].set_title("Orders by Weekday")
df.groupby("order_hour").order_id.nunique().plot(ax=axes[2], marker="o", color="#8172B2")
axes[2].set_title("Orders by Hour")
for a in axes: a.set_xlabel("")
save("09_seasonality")

# %% [markdown]
# ## 8. Correlations

# %%
num_cols = ["days_shipping_real", "days_shipping_scheduled", "shipping_delay_days", "order_item_discount",
            "order_item_discount_rate", "order_item_quantity", "sales_amount", "order_item_total",
            "profit_per_order", "profit_margin_pct", "product_price", "is_late"]
plt.figure(figsize=(10, 8))
sns.heatmap(df[num_cols].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0, square=True)
plt.title("Correlation Matrix")
save("10_correlation")

# %% [markdown]
# ## 9. Order status, fraud and payment type

# %%
st = df.order_status.value_counts()
print(st)
fraud = (df.assign(fraud=(df.order_status == "SUSPECTED_FRAUD"))
           .groupby(["market", "type"]).fraud.mean().mul(100).unstack().round(2))
plt.figure(figsize=(8, 4.5))
sns.heatmap(fraud, annot=True, fmt=".2f", cmap="Oranges", cbar_kws={"label": "Suspected fraud %"})
plt.title("Suspected Fraud % - Market x Payment Type"); plt.xlabel(""); plt.ylabel("")
save("11_fraud")

# %% [markdown]
# ## 10. Customers: Pareto and RFM

# %%
cust = (df.groupby("customer_id")
          .agg(last_order=("order_date", "max"), frequency=("order_id", "nunique"),
               monetary=("sales_amount", "sum")))
ref_date = df.order_date.max() + pd.Timedelta(days=1)
cust["recency_days"] = (ref_date - cust.last_order).dt.days

cust_sorted = cust.monetary.sort_values(ascending=False)
top20_share = cust_sorted.head(int(len(cust) * 0.2)).sum() / cust_sorted.sum() * 100
print(f"Top 20% of customers generate {top20_share:.1f}% of sales")

# Rule-based RFM segments (recency in days, frequency = orders, monetary = total sales)
q75 = cust.monetary.quantile(0.75)

def segment(r):
    if r.recency_days <= 180 and r.frequency >= 4 and r.monetary >= q75: return "Champion"
    if r.recency_days <= 180 and r.frequency >= 4: return "Loyal"
    if r.recency_days <= 180: return "Promising"
    if r.frequency >= 4: return "At risk"
    return "Dormant"

cust["segment"] = cust.apply(segment, axis=1)
seg = cust.groupby("segment").agg(customers=("monetary", "size"), avg_sales=("monetary", "mean"),
                                  total_sales=("monetary", "sum")).reindex(["Champion", "Loyal", "Promising", "At risk", "Dormant"])
print(seg)
seg["customers"].plot.bar(color="#4C72B0", figsize=(8, 4)); plt.title("Customers by RFM Segment")
plt.xlabel(""); plt.xticks(rotation=0)
save("12_rfm")

# %% [markdown]
# ## 11. Web access logs

# %%
print("Views by department:\n", logs.department_name.value_counts())
print("\nTop 10 products:\n", logs.product_name.value_counts().head(10))

fig, axes = plt.subplots(1, 3, figsize=(17, 4.5))
logs.department_name.value_counts().sort_values().plot.barh(ax=axes[0], color="#4C72B0")
axes[0].set_title("Page Views by Department")
logs.groupby("hour").size().plot(ax=axes[1], marker="o", color="#8172B2"); axes[1].set_title("Page Views by Hour")
logs.groupby("year_month").size().plot.bar(ax=axes[2], color="#55A868"); axes[2].set_title("Page Views by Month")
for a in axes: a.set_xlabel(""); a.set_ylabel("")
axes[2].tick_params(axis="x", rotation=0)
save("13_web_traffic")

# %%
# Web interest share vs sales share by department
web_share = logs.department_name.str.lower().value_counts(normalize=True) * 100
sales_share = df.assign(d=df.department_name.str.lower()).groupby("d").sales_amount.sum()
sales_share = sales_share / sales_share.sum() * 100
cmp = pd.concat([web_share.rename("web_view_share_%"), sales_share.rename("sales_share_%")], axis=1).dropna()
cmp.sort_values("web_view_share_%", ascending=False)

# %% [markdown]
# ## 12. Key findings
# 1. **Scale:** ~$36.8M in sales and ~$3.97M profit (10.8% margin) across 180K order items, Jan 2015 - Jan 2018 (2018 = January only).
# 2. **Delivery is the biggest problem:** 54.8% of items arrive late. Late rate by shipping mode: First Class 95.3%, Second Class 76.6%, Same Day 45.7%, Standard Class 38.1%. The faster, premium modes are the least reliable, so scheduled days are unrealistic for them.
# 3. **Markets:** Europe ($10.9M) and LATAM ($10.3M) lead; Africa is smallest ($2.3M). Late rates are 49-58% in every region, so the issue is systemic, not local.
# 4. **Discounts erode margin:** average item margin falls from 12.7% (no discount) to 9.6% (16-25% discount), while about 18-19% of items are loss-making at every discount level.
# 5. **Concentration:** the top 20% of customers generate ~50% of sales. Fan Shop is the largest department ($17.1M).
# 6. **Order status and payment type are linked:** suspected-fraud and cancelled orders appear only under TRANSFER, and each payment type maps to its own set of statuses. This looks like an artefact of the dataset, so confirm it with the data owner before drawing fraud conclusions.
# 7. **Dataset structure changes in Oct 2017:** orders switch from ~3 items per order to 1 item per order and the product mix changes, so the late-2017 sales drop is not a real business decline.
# 8. **Web logs vs sales:** compare department view share with sales share (section 11) to spot a conversion gap.
