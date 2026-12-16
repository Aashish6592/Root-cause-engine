<div align="center">

# 🔍 Metric Root-Cause Engine

### Revenue dropped. *Why?*

Detects unusual daily revenue drops and points to the business segment most likely behind them.

**Python • SQL (DuckDB) • pandas • NumPy • Streamlit**

[Problem](#-the-problem) • [How it works](#-how-it-works) • [Results](#-results) • [Quick start](#-quick-start) • [Limitations](#-limitations)

<img src="dashboard.png" alt="Dashboard showing revenue, alerts and the top suspect" width="750">

</div>

---

## 🎯 The Problem

A dashboard can show that revenue fell. Someone still has to work out **whether the fall is unusual** and **where it came from**.

This project automates that first investigation:

| Question | Answered by |
|---|---|
| Is this day's revenue unusually low? | Weekday-aware baseline and robust z-score |
| Which segment is responsible? | Scoring of region, category and customer type |
| Can the answer be trusted? | Testing against drops planted on purpose |

---

## ⚙️ How It Works

```text
generate.py  →  load.py  →  detect.py + rootcause.py  →  app.py
 (orders)       (DuckDB)     (find and explain drops)     (dashboard)
```

### 1. Detection

Each day is compared with the **median of the same weekday in the previous 4 weeks**, so weekends are compared with weekends.

```text
change = revenue / expected - 1
z      = change / (1.4826 × MAD of earlier changes)
alert  = z < -3  AND  change < -8%
```

MAD (median absolute deviation) measures normal noise over the previous 56 days. It is less affected by outliers than standard deviation.

### 2. Root-cause ranking

Every one- and two-dimension segment is compared with its 4-week average.

```text
excess = actual - expected × (growth rate of the rest of the business)
score  = -excess / √( expected × (1 - segment share) )
```

- **excess** is the loss beyond what the rest of the business shows.
- **score** adjusts for segment size, so large and small segments can be compared.

---

## 📊 Results

Tested on about 470K synthetic orders (January 2025 to June 2026) with **5 planted drops**.

| Recall | Precision | Root cause ranked first* |
|:---:|:---:|:---:|
| **4 / 5** | **4 / 5** | **5 / 5** |

<sub>*When the problem date is given to the engine.</sub>

| Date | What was planted | Total revenue change | Detected |
|---|---|:---:|:---:|
| 2025-06-10 | 60% of North orders removed | -16.7% | ✅ |
| 2025-08-13 | 30% of South orders removed | below threshold | ❌ |
| 2025-11-19 | 80% of Electronics orders removed | -20.3% | ✅ |
| 2026-01-21 | 70% of Grocery orders removed | -18.8% | ✅ |
| 2026-03-07 | Returning customers' order value cut 40% | -23.6% | ✅ |
| 2025-10-03 | *Nothing (false alarm)* | -15.5% | ⚠️ |

---

## 🚀 Quick Start

```bash
git clone https://github.com/YOUR-USERNAME/root-cause-engine.git
cd root-cause-engine

python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python generate.py              # create orders.csv
python load.py                  # load into DuckDB
python detect.py                # find unusual drops
python rootcause.py             # evaluate the engine
streamlit run app.py            # open the dashboard
```

---

## 📁 Project Structure

```text
root-cause-engine/
├── generate.py        # synthetic orders and planted drops
├── load.py            # DuckDB table, daily view, SQL checks
├── detect.py          # baseline, z-score, alerts
├── rootcause.py       # segment ranking and evaluation
├── app.py             # Streamlit dashboard
├── requirements.txt
├── dashboard.png
└── README.md
```

---

## ⚠️ Limitations

- **Small drops can be missed.** Detection watches total revenue only.
- **False alarms happen**, and the engine still names a suspect for them.
- **The data is synthetic** and simple. Real data will be harder.
- **The test set is small**: 5 planted drops are not enough to generalise.
- **Long-running problems** would gradually distort the baseline.

---

## 🗺️ Roadmap

- [ ] Segment-level detection with false-alarm control
- [ ] Split revenue change into order count and order value
- [ ] Larger randomised test set
- [ ] Validation on a public real-world dataset
- [ ] Plain-English incident summaries

---

<div align="center">

**Built by Aashish**

</div> 