from itertools import combinations
from operator import truth
from operator import truth
import duckdb
import numpy as np
import pandas as pd

con = duckdb.connect("shop.duckdb")
orders = con.sql("""
    SELECT order_date, region, category, customer_type, SUM(amount) AS revenue
    FROM orders
    GROUP BY ALL
""").df()
con.close()

DIMS = ["region", "category", "customer_type"]

def root_cause(date):
    date = pd.Timestamp(date)
    past = [date - pd.Timedelta(weeks=k) for k in range(1, 5)]
    actual = orders[orders.order_date == date].groupby(DIMS).revenue.sum()
    expected = orders[orders.order_date.isin(past)].groupby(DIMS).revenue.sum() / 4
    seg = pd.concat([actual.rename("actual"), expected.rename("expected")],
                    axis=1).fillna(0).reset_index()
    A, E = seg.actual.sum(), seg.expected.sum()

    results = []
    for size in (1, 2):
        for dims in combinations(DIMS, size):
            for key, g in seg.groupby(list(dims)):
                a, e = g.actual.sum(), g.expected.sum()
                excess = a - e * (A - a) / (E - e)      # baaki business se zyada nuksaan
                score = -excess / np.sqrt(e * (1 - e / E))
                name = ", ".join(f"{d}={v}" for d, v in zip(dims, key))
                results.append((name, round(excess), round(score)))

    table = pd.DataFrame(results, columns=["segment", "excess_loss", "score"])
    return table.sort_values("score", ascending=False).head(3)
     
if __name__ == "__main__":
    truth = {
        "2025-06-10": "region=North",
        "2025-08-13": "region=South",
        "2025-11-19": "category=Electronics",
        "2026-01-21": "category=Grocery",
        "2026-03-07": "customer_type=Returning",
    }

    alerts = pd.read_csv("alerts.csv").order_date.astype(str).str[:10].tolist()
    hits = [d for d in alerts if d in truth]

    print("Recall:", len(hits), "/", len(truth))
    print("Precision:", len(hits), "/", len(alerts))

    correct = sum(root_cause(d).segment.iloc[0] == c for d, c in truth.items())
    print("Root cause right:", correct, "/", len(truth))