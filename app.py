import pandas as pd
import streamlit as st
from rootcause import root_cause

st.title("WHY REVENUE DROPPED?")

df = pd.read_csv("daily_results.csv", parse_dates=["order_date"])
st.line_chart(df.set_index("order_date")[["revenue", "expected"]])

alerts = df[(df.z < -3) & (df.change < -0.08)]
date = st.selectbox("Alert Date", alerts.order_date.dt.strftime("%Y-%m-%d"))
row = alerts[alerts.order_date == date].iloc[0]
causes = root_cause(date)

a, b = st.columns(2)
a.metric("Revenue", f"₹{row.revenue:,.0f}", f"{row.change:.1%}")
b.metric("Expected", f"₹{row.expected:,.0f}")

st.subheader("Biggest Suspect: " + causes.segment.iloc[0])
st.dataframe(causes, hide_index=True)