import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import numpy as np
from datetime import date

st.set_page_config(page_title="Advanced Expense Tracker", layout="wide")

# Database
conn = sqlite3.connect("expenses.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT,
    date DATE,
    category TEXT,
    description TEXT,
    amount REAL,
    payment_mode TEXT
)
""")
conn.commit()

# User
st.sidebar.title("👤 User")
user = st.sidebar.text_input("Username", "rahul")

# Add Expense
st.sidebar.header("➕ Add Expense")
with st.sidebar.form("expense_form", clear_on_submit=True):
    exp_date = st.date_input("Date", date.today())
    category = st.selectbox("Category", ["Food","Transport","Rent","Shopping","Bills","Health","Entertainment","Other"])
    description = st.text_input("Description")
    amount = st.number_input("Amount", min_value=0.0)
    payment_mode = st.selectbox("Payment Mode", ["Cash","Card","UPI","Net Banking"])
    submit = st.form_submit_button("Add")

if submit:
    c.execute(
        "INSERT INTO expenses (user, date, category, description, amount, payment_mode) VALUES (?, ?, ?, ?, ?, ?)",
        (user, exp_date, category, description, amount, payment_mode)
    )
    conn.commit()
    st.success("✅ Expense added")

# Load Data
df = pd.read_sql("SELECT * FROM expenses WHERE user=?", conn, params=(user,), parse_dates=["date"])

st.title("💰 Advanced Expense Tracker")

if df.empty:
    st.info("Add expenses to see analytics.")
    st.stop()

df["Month"] = df["date"].dt.to_period("M").astype(str)
df["Weekday"] = df["date"].dt.day_name()

# KPIs
total = df["amount"].sum()
avg_daily = df.groupby("date")["amount"].sum().mean()
burn_rate = total / df["date"].nunique()
savings_rate = max(0, 100 - (burn_rate / (burn_rate + 500)) * 100)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Spend", f"₹{total:,.0f}")
k2.metric("Daily Burn Rate", f"₹{burn_rate:,.0f}")
k3.metric("Avg Daily Expense", f"₹{avg_daily:,.0f}")
k4.metric("Savings Rate", f"{savings_rate:.1f}%")

st.divider()

# Monthly Trend
st.subheader("📈 Monthly Expense Trend")
monthly = df.groupby("Month")["amount"].sum().reset_index()
st.plotly_chart(px.line(monthly, x="Month", y="amount", markers=True), use_container_width=True)

# Category Analysis
st.subheader("📊 Category Contribution")
cat = df.groupby("category")["amount"].sum().reset_index()
st.plotly_chart(px.pie(cat, values="amount", names="category", hole=0.4), use_container_width=True)

# Payment Mode Analysis
st.subheader("💳 Payment Mode Usage")
pay = df.groupby("payment_mode")["amount"].sum().reset_index()
st.plotly_chart(px.bar(pay, x="payment_mode", y="amount"), use_container_width=True)

# Weekday vs Weekend
st.subheader("📆 Spending by Day")
day = df.groupby("Weekday")["amount"].sum().reset_index()
st.plotly_chart(px.bar(day, x="Weekday", y="amount"), use_container_width=True)

# Anomaly Detection
st.subheader("🚨 Unusual Expenses")
threshold = df["amount"].mean() + 2 * df["amount"].std()
anomalies = df[df["amount"] > threshold]
st.dataframe(anomalies, use_container_width=True)

# Forecast (Simple)
st.subheader("🔮 Next Month Forecast (Simple)")
forecast_value = monthly["amount"].mean()
st.metric("Estimated Next Month Spend", f"₹{forecast_value:,.0f}")

# Table
st.subheader("📄 Expense Records")
st.dataframe(df.sort_values("date", ascending=False), use_container_width=True)

# Download
st.download_button(
    "⬇ Download Data",
    df.to_csv(index=False).encode("utf-8"),
    "advanced_expenses.csv",
    "text/csv"
)
