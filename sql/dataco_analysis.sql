/* =====================================================================
   DataCo Smart Supply Chain - SQL Analysis
   Source: DataCo_cleaned.csv (orders) + access_logs_cleaned.csv (web_logs)
   Dialect: standard SQL, tested logic; written for PostgreSQL / MySQL 8+
   Grain  : one row in `orders` = one order ITEM (order_id repeats)
            -> use COUNT(DISTINCT order_id) for number of orders
   ===================================================================== */

/* ---------------------------------------------------------------------
   0. TABLE SETUP
   --------------------------------------------------------------------- */
DROP TABLE IF EXISTS orders;
CREATE TABLE orders (
    type                      VARCHAR(20),
    days_shipping_real        INT,
    days_shipping_scheduled   INT,
    delivery_status           VARCHAR(30),
    late_delivery_risk        INT,
    category_id               INT,
    category_name             VARCHAR(60),
    customer_city             VARCHAR(60),
    customer_country          VARCHAR(40),
    customer_id               INT,
    customer_segment          VARCHAR(20),
    customer_state            VARCHAR(10),
    customer_zipcode          INT,
    department_id             INT,
    department_name           VARCHAR(40),
    latitude                  NUMERIC(10,6),
    longitude                 NUMERIC(10,6),
    market                    VARCHAR(20),
    order_city                VARCHAR(80),
    order_country             VARCHAR(60),
    order_id                  INT,
    order_item_discount       NUMERIC(10,2),
    order_item_discount_rate  NUMERIC(6,3),
    order_item_id             INT PRIMARY KEY,
    order_item_profit_ratio   NUMERIC(8,3),
    order_item_quantity       INT,
    sales_amount              NUMERIC(10,2),
    order_item_total          NUMERIC(10,2),
    profit_per_order          NUMERIC(10,2),
    order_region              VARCHAR(40),
    order_state               VARCHAR(80),
    order_status              VARCHAR(20),
    product_card_id           INT,
    product_name              VARCHAR(120),
    product_price             NUMERIC(10,2),
    shipping_mode             VARCHAR(20),
    customer_name             VARCHAR(80),
    order_date                TIMESTAMP,
    shipping_date             TIMESTAMP,
    order_year                INT,
    order_month               INT,
    order_month_name          VARCHAR(5),
    order_year_month          VARCHAR(7),
    order_weekday             VARCHAR(12),
    order_hour                INT,
    shipping_delay_days       INT,
    is_late                   INT,
    is_loss_making            INT,
    profit_margin_pct         NUMERIC(8,2),
    discount_amount_pct       NUMERIC(8,2),
    is_fraud_or_cancelled     INT
);

DROP TABLE IF EXISTS web_logs;
CREATE TABLE web_logs (
    product_name     VARCHAR(120),
    category_name    VARCHAR(60),
    visit_datetime   TIMESTAMP,
    month            VARCHAR(5),
    hour             INT,
    department_name  VARCHAR(40),
    ip_address       VARCHAR(45),
    url              VARCHAR(400),
    visit_date       DATE,
    weekday          VARCHAR(12),
    year_month       VARCHAR(7)
);

/* PostgreSQL load (run in psql):
   \copy orders   FROM 'DataCo_cleaned.csv'        CSV HEADER
   \copy web_logs FROM 'access_logs_cleaned.csv'   CSV HEADER
   MySQL load:
   LOAD DATA LOCAL INFILE 'DataCo_cleaned.csv' INTO TABLE orders
   FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' IGNORE 1 LINES;
   (blank latitude/longitude/zipcode cells load as NULL in PostgreSQL;
    in MySQL wrap them with NULLIF(@var,'') in the column list.)          */


/* ---------------------------------------------------------------------
   1. DATA VALIDATION
   --------------------------------------------------------------------- */
-- 1.1 Row counts and date range
SELECT COUNT(*)                  AS total_rows,
       COUNT(DISTINCT order_id)  AS total_orders,
       COUNT(DISTINCT customer_id) AS total_customers,
       COUNT(DISTINCT product_card_id) AS total_products,
       MIN(order_date)           AS first_order,
       MAX(order_date)           AS last_order
FROM orders;

-- 1.2 Duplicate check on the primary key (expect 0 rows)
SELECT order_item_id, COUNT(*) AS n
FROM orders
GROUP BY order_item_id
HAVING COUNT(*) > 1;

-- 1.3 NULL audit on key columns
SELECT SUM(CASE WHEN latitude  IS NULL THEN 1 ELSE 0 END) AS null_latitude,
       SUM(CASE WHEN customer_zipcode IS NULL THEN 1 ELSE 0 END) AS null_zipcode,
       SUM(CASE WHEN sales_amount IS NULL THEN 1 ELSE 0 END) AS null_sales
FROM orders;

-- 1.4 Business-rule check: item total should equal sales - discount (expect ~0 rows)
SELECT COUNT(*) AS mismatched_rows
FROM orders
WHERE ABS(order_item_total - (sales_amount - order_item_discount)) > 0.05;


/* ---------------------------------------------------------------------
   2. HEADLINE KPIs
   --------------------------------------------------------------------- */
SELECT COUNT(DISTINCT order_id)                         AS orders,
       ROUND(SUM(sales_amount), 2)                      AS total_sales,
       ROUND(SUM(profit_per_order), 2)                  AS total_profit,
       ROUND(100.0 * SUM(profit_per_order) / SUM(sales_amount), 2) AS profit_margin_pct,
       ROUND(SUM(sales_amount) / COUNT(DISTINCT order_id), 2)      AS avg_order_value,
       ROUND(100.0 * SUM(is_late) / COUNT(*), 2)        AS late_delivery_pct,
       ROUND(100.0 * SUM(is_loss_making) / COUNT(*), 2) AS loss_making_pct,
       ROUND(100.0 * SUM(is_fraud_or_cancelled) / COUNT(*), 2) AS fraud_cancel_pct
FROM orders;


/* ---------------------------------------------------------------------
   3. SALES & PROFIT BREAKDOWNS
   --------------------------------------------------------------------- */
-- 3.1 By market (with share of total sales via window function)
SELECT market,
       COUNT(DISTINCT order_id)               AS orders,
       ROUND(SUM(sales_amount), 0)            AS sales,
       ROUND(SUM(profit_per_order), 0)        AS profit,
       ROUND(100.0 * SUM(profit_per_order) / SUM(sales_amount), 2) AS margin_pct,
       ROUND(100.0 * SUM(sales_amount) / SUM(SUM(sales_amount)) OVER (), 2) AS sales_share_pct
FROM orders
GROUP BY market
ORDER BY sales DESC;

-- 3.2 By order region
SELECT order_region,
       ROUND(SUM(sales_amount), 0)     AS sales,
       ROUND(SUM(profit_per_order), 0) AS profit,
       ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_pct
FROM orders
GROUP BY order_region
ORDER BY sales DESC;

-- 3.3 Top 10 destination countries
SELECT order_country,
       ROUND(SUM(sales_amount), 0)     AS sales,
       ROUND(SUM(profit_per_order), 0) AS profit
FROM orders
GROUP BY order_country
ORDER BY sales DESC
LIMIT 10;

-- 3.4 By department
SELECT department_name,
       ROUND(SUM(sales_amount), 0)     AS sales,
       ROUND(SUM(profit_per_order), 0) AS profit,
       ROUND(100.0 * SUM(profit_per_order) / SUM(sales_amount), 2) AS margin_pct
FROM orders
GROUP BY department_name
ORDER BY sales DESC;

-- 3.5 Top 10 categories by profit
SELECT category_name,
       ROUND(SUM(sales_amount), 0)     AS sales,
       ROUND(SUM(profit_per_order), 0) AS profit,
       SUM(order_item_quantity)        AS units_sold
FROM orders
GROUP BY category_name
ORDER BY profit DESC
LIMIT 10;

-- 3.6 Top 10 and bottom 10 products by profit
SELECT 'Top 10' AS bucket, product_name, ROUND(SUM(profit_per_order), 0) AS profit
FROM orders
GROUP BY product_name
ORDER BY profit DESC
LIMIT 10;

SELECT 'Bottom 10' AS bucket, product_name, ROUND(SUM(profit_per_order), 0) AS profit
FROM orders
GROUP BY product_name
ORDER BY profit ASC
LIMIT 10;

-- 3.7 Customer segment performance
SELECT customer_segment,
       COUNT(DISTINCT customer_id)  AS customers,
       ROUND(SUM(sales_amount), 0)  AS sales,
       ROUND(SUM(sales_amount) / COUNT(DISTINCT customer_id), 0) AS sales_per_customer
FROM orders
GROUP BY customer_segment
ORDER BY sales DESC;

-- 3.8 Payment type mix
SELECT type AS payment_type,
       COUNT(*) AS items,
       ROUND(SUM(sales_amount), 0) AS sales,
       ROUND(100.0 * SUM(is_fraud_or_cancelled) / COUNT(*), 2) AS fraud_cancel_pct
FROM orders
GROUP BY type
ORDER BY sales DESC;


/* ---------------------------------------------------------------------
   4. DELIVERY PERFORMANCE
   --------------------------------------------------------------------- */
-- 4.1 Delivery status distribution
SELECT delivery_status,
       COUNT(*) AS items,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM orders
GROUP BY delivery_status
ORDER BY items DESC;

-- 4.2 Late % and average delay by shipping mode
SELECT shipping_mode,
       COUNT(*) AS items,
       ROUND(AVG(days_shipping_scheduled), 2) AS avg_scheduled_days,
       ROUND(AVG(days_shipping_real), 2)      AS avg_real_days,
       ROUND(AVG(shipping_delay_days), 2)     AS avg_delay_days,
       ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_pct
FROM orders
GROUP BY shipping_mode
ORDER BY late_pct DESC;

-- 4.3 Late % by market and shipping mode (cross-tab, pivot via CASE)
SELECT market,
       ROUND(100.0 * SUM(CASE WHEN shipping_mode = 'Standard Class' THEN is_late END)
             / NULLIF(SUM(CASE WHEN shipping_mode = 'Standard Class' THEN 1 END), 0), 1) AS standard_late_pct,
       ROUND(100.0 * SUM(CASE WHEN shipping_mode = 'Second Class' THEN is_late END)
             / NULLIF(SUM(CASE WHEN shipping_mode = 'Second Class' THEN 1 END), 0), 1)   AS second_late_pct,
       ROUND(100.0 * SUM(CASE WHEN shipping_mode = 'First Class' THEN is_late END)
             / NULLIF(SUM(CASE WHEN shipping_mode = 'First Class' THEN 1 END), 0), 1)    AS first_late_pct,
       ROUND(100.0 * SUM(CASE WHEN shipping_mode = 'Same Day' THEN is_late END)
             / NULLIF(SUM(CASE WHEN shipping_mode = 'Same Day' THEN 1 END), 0), 1)       AS sameday_late_pct
FROM orders
GROUP BY market
ORDER BY market;

-- 4.4 Late % by region, worst first
SELECT order_region,
       COUNT(*) AS items,
       ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_pct
FROM orders
GROUP BY order_region
ORDER BY late_pct DESC;

-- 4.5 Late % by department
SELECT department_name,
       ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_pct
FROM orders
GROUP BY department_name
ORDER BY late_pct DESC;

-- 4.6 Monthly late-delivery trend
SELECT order_year_month,
       ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_pct
FROM orders
GROUP BY order_year_month
ORDER BY order_year_month;

-- 4.7 Profit lost to late deliveries
SELECT CASE WHEN is_late = 1 THEN 'Late' ELSE 'Not late' END AS delivery,
       COUNT(*) AS items,
       ROUND(AVG(profit_per_order), 2) AS avg_profit_per_item,
       ROUND(AVG(sales_amount), 2)     AS avg_sales_per_item
FROM orders
WHERE delivery_status <> 'Shipping canceled'
GROUP BY is_late;


/* ---------------------------------------------------------------------
   5. PROFITABILITY & DISCOUNTS
   --------------------------------------------------------------------- */
-- 5.1 Loss-making items by category (CTE + ranking)
WITH cat AS (
    SELECT category_name,
           COUNT(*) AS items,
           SUM(is_loss_making) AS loss_items,
           ROUND(SUM(CASE WHEN profit_per_order < 0 THEN profit_per_order ELSE 0 END), 0) AS total_loss
    FROM orders
    GROUP BY category_name
)
SELECT category_name, items, loss_items,
       ROUND(100.0 * loss_items / items, 2) AS loss_pct,
       total_loss,
       RANK() OVER (ORDER BY total_loss ASC) AS loss_rank
FROM cat
ORDER BY loss_rank
LIMIT 10;

-- 5.2 Discount band vs profit
SELECT CASE WHEN order_item_discount_rate = 0     THEN '0%'
            WHEN order_item_discount_rate <= 0.05 THEN '1-5%'
            WHEN order_item_discount_rate <= 0.10 THEN '6-10%'
            WHEN order_item_discount_rate <= 0.15 THEN '11-15%'
            ELSE '16-25%' END AS discount_band,
       COUNT(*) AS items,
       ROUND(AVG(profit_margin_pct), 2) AS avg_margin_pct,
       ROUND(100.0 * SUM(is_loss_making) / COUNT(*), 2) AS loss_pct
FROM orders
GROUP BY 1
ORDER BY MIN(order_item_discount_rate);

-- 5.3 Average margin by shipping mode
SELECT shipping_mode,
       ROUND(AVG(profit_margin_pct), 2) AS avg_margin_pct
FROM orders
GROUP BY shipping_mode
ORDER BY avg_margin_pct DESC;


/* ---------------------------------------------------------------------
   6. CUSTOMER ANALYSIS
   --------------------------------------------------------------------- */
-- 6.1 Top 10 customers by sales
SELECT customer_id, customer_name,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(sales_amount), 0) AS sales
FROM orders
GROUP BY customer_id, customer_name
ORDER BY sales DESC
LIMIT 10;

-- 6.2 Pareto: share of sales from the top 20% of customers
WITH cust AS (
    SELECT customer_id, SUM(sales_amount) AS sales
    FROM orders GROUP BY customer_id
), ranked AS (
    SELECT sales,
           NTILE(5) OVER (ORDER BY sales DESC) AS quintile
    FROM cust
)
SELECT quintile,
       COUNT(*) AS customers,
       ROUND(SUM(sales), 0) AS sales,
       ROUND(100.0 * SUM(sales) / SUM(SUM(sales)) OVER (), 2) AS share_pct
FROM ranked
GROUP BY quintile
ORDER BY quintile;

-- 6.3 Rule-based RFM segments (recency in days from the day after the last order)
--     Date subtraction below is PostgreSQL; in MySQL use DATEDIFF((SELECT max_d FROM ref), c.last_order) + 1
WITH ref AS (SELECT MAX(order_date) AS max_d FROM orders),
cust AS (
    SELECT customer_id,
           MAX(order_date)            AS last_order,
           COUNT(DISTINCT order_id)   AS frequency,
           SUM(sales_amount)          AS monetary
    FROM orders
    GROUP BY customer_id
),
rfm AS (
    SELECT c.*,
           CAST((SELECT max_d FROM ref) AS DATE) - CAST(c.last_order AS DATE) + 1 AS recency_days,
           NTILE(4) OVER (ORDER BY monetary) AS m_quartile        -- 4 = top 25% by spend
    FROM cust c
)
SELECT CASE WHEN recency_days <= 180 AND frequency >= 4 AND m_quartile = 4 THEN 'Champion'
            WHEN recency_days <= 180 AND frequency >= 4 THEN 'Loyal'
            WHEN recency_days <= 180 THEN 'Promising'
            WHEN frequency >= 4 THEN 'At risk'
            ELSE 'Dormant' END AS rfm_segment,
       COUNT(*)                   AS customers,
       ROUND(AVG(monetary), 0)    AS avg_sales,
       ROUND(SUM(monetary), 0)    AS total_sales
FROM rfm
GROUP BY 1
ORDER BY total_sales DESC;

-- 6.4 Repeat vs one-time customers
SELECT CASE WHEN n = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
       COUNT(*) AS customers
FROM (SELECT customer_id, COUNT(DISTINCT order_id) AS n FROM orders GROUP BY customer_id) t
GROUP BY 1;


/* ---------------------------------------------------------------------
   7. TIME-SERIES ANALYSIS (window functions)
   --------------------------------------------------------------------- */
-- 7.1 Monthly sales with MoM growth and 3-month moving average
WITH m AS (
    SELECT order_year_month, SUM(sales_amount) AS sales, SUM(profit_per_order) AS profit
    FROM orders
    GROUP BY order_year_month
)
SELECT order_year_month,
       ROUND(sales, 0) AS sales,
       ROUND(100.0 * (sales - LAG(sales) OVER (ORDER BY order_year_month))
             / LAG(sales) OVER (ORDER BY order_year_month), 2) AS mom_growth_pct,
       ROUND(AVG(sales) OVER (ORDER BY order_year_month
             ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0) AS moving_avg_3m,
       ROUND(SUM(sales) OVER (ORDER BY order_year_month), 0) AS running_total
FROM m
ORDER BY order_year_month;

-- 7.2 Yearly sales and YoY growth
WITH y AS (
    SELECT order_year, SUM(sales_amount) AS sales, SUM(profit_per_order) AS profit
    FROM orders GROUP BY order_year
)
SELECT order_year,
       ROUND(sales, 0) AS sales,
       ROUND(profit, 0) AS profit,
       ROUND(100.0 * (sales - LAG(sales) OVER (ORDER BY order_year))
             / LAG(sales) OVER (ORDER BY order_year), 2) AS yoy_growth_pct
FROM y
ORDER BY order_year;

-- 7.3 Seasonality: average sales by calendar month
SELECT order_month, order_month_name,
       ROUND(SUM(sales_amount), 0) AS sales
FROM orders
GROUP BY order_month, order_month_name
ORDER BY order_month;

-- 7.4 Day-of-week and hour-of-day demand
SELECT order_weekday, COUNT(DISTINCT order_id) AS orders
FROM orders GROUP BY order_weekday ORDER BY orders DESC;

SELECT order_hour, COUNT(DISTINCT order_id) AS orders
FROM orders GROUP BY order_hour ORDER BY order_hour;


/* ---------------------------------------------------------------------
   8. FRAUD & CANCELLATIONS
   --------------------------------------------------------------------- */
-- 8.1 Order status distribution
SELECT order_status,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_items
FROM orders
GROUP BY order_status
ORDER BY orders DESC;

-- 8.2 Suspected fraud by payment type and market
SELECT market, type AS payment_type,
       SUM(CASE WHEN order_status = 'SUSPECTED_FRAUD' THEN 1 ELSE 0 END) AS fraud_items,
       ROUND(100.0 * SUM(CASE WHEN order_status = 'SUSPECTED_FRAUD' THEN 1 ELSE 0 END)
             / COUNT(*), 2) AS fraud_pct
FROM orders
GROUP BY market, type
ORDER BY fraud_pct DESC
LIMIT 10;

-- 8.3 Sales value tied up in fraud / cancelled / on-hold orders
SELECT order_status,
       ROUND(SUM(sales_amount), 0) AS sales_value
FROM orders
WHERE order_status IN ('SUSPECTED_FRAUD', 'CANCELED', 'ON_HOLD', 'PAYMENT_REVIEW')
GROUP BY order_status
ORDER BY sales_value DESC;


/* ---------------------------------------------------------------------
   9. WEB ACCESS LOGS
   --------------------------------------------------------------------- */
-- 9.1 Traffic by department
SELECT department_name, COUNT(*) AS page_views,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct
FROM web_logs
GROUP BY department_name
ORDER BY page_views DESC;

-- 9.2 Top 10 most viewed products
SELECT product_name, COUNT(*) AS views
FROM web_logs
GROUP BY product_name
ORDER BY views DESC
LIMIT 10;

-- 9.3 Peak hours
SELECT hour, COUNT(*) AS views
FROM web_logs GROUP BY hour ORDER BY hour;

-- 9.4 Monthly traffic and unique visitors
SELECT year_month, COUNT(*) AS views, COUNT(DISTINCT ip_address) AS unique_ips
FROM web_logs
GROUP BY year_month
ORDER BY year_month;

-- 9.5 Web interest vs sales share by department (demand-vs-conversion view)
WITH w AS (
    SELECT LOWER(department_name) AS dept, COUNT(*) AS views FROM web_logs GROUP BY 1
), s AS (
    SELECT LOWER(department_name) AS dept, SUM(sales_amount) AS sales FROM orders GROUP BY 1
)
SELECT w.dept,
       ROUND(100.0 * w.views / SUM(w.views) OVER (), 2) AS view_share_pct,
       ROUND(100.0 * s.sales / SUM(s.sales) OVER (), 2) AS sales_share_pct
FROM w JOIN s ON w.dept = s.dept
ORDER BY view_share_pct DESC;


/* ---------------------------------------------------------------------
   10. VIEWS FOR POWER BI
   --------------------------------------------------------------------- */
CREATE VIEW vw_kpi_monthly AS
SELECT order_year_month, market, shipping_mode, customer_segment,
       COUNT(DISTINCT order_id)  AS orders,
       SUM(sales_amount)         AS sales,
       SUM(profit_per_order)     AS profit,
       SUM(is_late)              AS late_items,
       COUNT(*)                  AS items,
       SUM(is_loss_making)       AS loss_items
FROM orders
GROUP BY order_year_month, market, shipping_mode, customer_segment;

CREATE VIEW vw_product_performance AS
SELECT product_name, category_name, department_name,
       SUM(order_item_quantity) AS units,
       SUM(sales_amount)        AS sales,
       SUM(profit_per_order)    AS profit,
       AVG(order_item_discount_rate) AS avg_discount_rate
FROM orders
GROUP BY product_name, category_name, department_name;
