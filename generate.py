import numpy as np
import pandas as pd

rng = np.random.default_rng(42)   # same data on every run

dates = pd.date_range("2025-01-01", "2026-06-30")
regions = ["North", "South", "East", "West"]
categories = ["Electronics", "Fashion", "Grocery", "Home"]

daily = []
for date in dates:
    is_weekend = date.dayofweek >= 5          # 5 = Saturday, 6 = Sunday
    n = rng.poisson(1040 if is_weekend else 800)

    daily.append(pd.DataFrame({
        "order_date": date,
        "region": rng.choice(regions, n),
        "category": rng.choice(categories, n),
        "customer_type": rng.choice(["New", "Returning"], n, p=[0.4, 0.6]),
        "amount": rng.lognormal(mean=6.8, sigma=0.4, size=n).round(2),
    }))

orders = pd.concat(daily, ignore_index=True)
def drop_orders(date, column, value, share):
    global orders
    hit = (orders.order_date == date) & (orders[column] == value)
    orders = orders.drop(orders[hit].sample(frac=share, random_state=1).index)

drop_orders("2025-06-10", "region", "North", 0.6)
drop_orders("2025-11-19", "category", "Electronics", 0.8)
drop_orders("2025-08-13", "region", "South", 0.3)      
drop_orders("2026-01-21", "category", "Grocery", 0.7)  

hit = (orders.order_date == "2026-03-07") & (orders.customer_type == "Returning")
orders.loc[hit, "amount"] *= 0.6
orders.insert(0, "order_id", range(1, len(orders) + 1))
orders.to_csv("orders.csv", index=False)

# checks
print("Total orders:", len(orders))
print(orders.head())

per_day = orders.groupby("order_date").size()
print("Weekday average:", per_day[per_day.index.dayofweek < 5].mean())
print("Weekend average:", per_day[per_day.index.dayofweek >= 5].mean())