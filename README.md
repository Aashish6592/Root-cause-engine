# Metric Root-Cause Engine

Finds unusual daily revenue drops and shows which segment most likely caused them.

![Dashboard](dashboard.png)

## Tech stack
Python, SQL (DuckDB), pandas, NumPy, Streamlit

## How it works
1. Generate synthetic orders and plant known revenue drops
2. Load the data into DuckDB
3. Compare each day with the median of the same weekday in the last 4 weeks
4. Flag drops using a robust z-score (MAD)
5. Rank segments by loss beyond the rest of the business

## Run
```
pip install -r requirements.txt
python generate.py
python load.py
python detect.py
python rootcause.py
streamlit run app.py
```

## Results (synthetic data, 5 planted drops)
| Measure | Result |
|---|---|
| Recall | 4/5 |
| Precision | 4/5 |
| Root cause ranked first (dates given) | 5/5 |

## Limitations
- A 30% drop in one region was missed, as total revenue moved too little
- One false alarm, and the engine still names a suspect for it
- Data is synthetic and has one cause per problem day

## Next steps
- Detect drops at segment level
- Test on real-world data