import duckdb

con = duckdb.connect("shop.duckdb")

con.execute("""
    CREATE OR REPLACE TABLE orders AS
    SELECT * FROM read_csv_auto('orders.csv')
""")

con.execute("""
    CREATE OR REPLACE VIEW daily AS
    SELECT order_date, COUNT(*) AS orders, SUM(amount) AS revenue
    FROM orders
    GROUP BY order_date
""")

print(con.sql("SELECT COUNT(*) AS total_orders FROM orders"))

# Compare each day with the same weekday last week
print(con.sql("""
    SELECT order_date, revenue,
           LAG(revenue, 7) OVER (ORDER BY order_date) AS last_week,
           ROUND(100 * (revenue / LAG(revenue, 7) OVER (ORDER BY order_date) - 1), 1) AS change_pct
    FROM daily
    ORDER BY order_date DESC
    LIMIT 10
"""))

con.close()