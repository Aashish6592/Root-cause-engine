import duckdb
import numpy as np
import pandas as pd

con = duckdb.connect("shop.duckdb")
df = con.sql("SELECT order_date, revenue FROM daily ORDER BY order_date").df()
con.close()

# expected = same weekday ke pichhle 4 hafton ka median
past = pd.concat([df.revenue.shift(7 * k) for k in range(1, 5)], axis=1)
df["expected"] = past.median(axis=1, skipna=False)
df["change"] = df.revenue / df.expected - 1

# normal noise kitna hai (sirf pichhle dino se)
mad = df.change.shift(1).rolling(56, min_periods=28).apply(
    lambda x: np.median(np.abs(x - np.median(x))), raw=True)
df["z"] = df.change / (1.4826 * mad)

alerts = df[(df.z < -3) & (df.change < -0.08)]
print(alerts.to_string(index=False))
alerts.to_csv("alerts.csv", index=False)