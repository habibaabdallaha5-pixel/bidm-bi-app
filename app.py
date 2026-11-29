"""Executive BI dashboard: UK online gift retailer, Dec 2010 - Dec 2011.

Data: UCI Online Retail (CC BY 4.0), cleaned and aggregated to invoice x category.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Online Retail BI Dashboard", page_icon="📊", layout="wide")

DATA = Path(__file__).parent / "data" / "online_retail_orders.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["InvoiceDate"])
    df["Month"] = df["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    df["Weekday"] = df["InvoiceDate"].dt.day_name()
    df["Hour"] = df["InvoiceDate"].dt.hour
    return df


def pct_delta(cur: float, prev: float):
    if prev and prev > 0:
        return f"{(cur - prev) / prev * 100:+.1f}% vs previous period"
    return None


def kpis(d: pd.DataFrame) -> dict:
    orders = d["InvoiceNo"].nunique()
    rev = d["Revenue"].sum()
    return {
        "rev": rev,
        "orders": orders,
        "aov": rev / orders if orders else 0.0,
        "cust": d["CustomerID"].nunique(),
    }


df = load_data()

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
dmin, dmax = df["InvoiceDate"].min().date(), df["InvoiceDate"].max().date()
date_range = st.sidebar.date_input("Date range", (max(dmin, pd.Timestamp("2011-06-01").date()), dmax), min_value=dmin, max_value=dmax)
countries = sorted(df["Country"].unique())
sel_countries = st.sidebar.multiselect("Country", countries, default=countries)
cats = sorted(df["Category"].unique())
sel_cats = st.sidebar.multiselect("Product category", cats, default=cats)
min_order = st.sidebar.slider("Minimum order value (GBP)", 0, 1000, 0, step=10)

st.title("📊 Online Retail Executive Dashboard")
st.caption("UK-based online gift retailer, Dec 2010 to Dec 2011. Source: UCI Online Retail dataset (CC BY 4.0).")

if not isinstance(date_range, tuple) or len(date_range) != 2:
    st.info("Pick both a start and an end date to continue.")
    st.stop()
start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]) + pd.Timedelta(days=1)

base = df[df["Country"].isin(sel_countries) & df["Category"].isin(sel_cats)]
inv_total = base.groupby("InvoiceNo")["Revenue"].transform("sum")
base = base[inv_total >= min_order]
filtered = base[(base["InvoiceDate"] >= start) & (base["InvoiceDate"] < end)]

# Empty-state handling
if filtered.empty:
    st.warning("No data matches the current filters. Widen the date range or select more countries/categories.")
    st.stop()

# Previous period of equal length, for KPI deltas
span = end - start
prev = base[(base["InvoiceDate"] >= start - span) & (base["InvoiceDate"] < start)]
cur_k, prev_k = kpis(filtered), kpis(prev)

# ---------------- KPI cards ----------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total revenue", f"£{cur_k['rev']:,.0f}", pct_delta(cur_k["rev"], prev_k["rev"]))
c2.metric("Orders", f"{cur_k['orders']:,}", pct_delta(cur_k["orders"], prev_k["orders"]))
c3.metric("Avg order value", f"£{cur_k['aov']:,.2f}", pct_delta(cur_k["aov"], prev_k["aov"]))
c4.metric("Active customers", f"{cur_k['cust']:,}", pct_delta(cur_k["cust"], prev_k["cust"]))
if prev.empty:
    st.caption("No earlier period in the data for this selection, so deltas are hidden.")

# ---------------- Automated insight ----------------
by_cat = filtered.groupby("Category")["Revenue"].sum().sort_values(ascending=False)
by_cty = filtered.groupby("Country")["Revenue"].sum().sort_values(ascending=False)
by_month = filtered.groupby("Month")["Revenue"].sum()
top_cat, top_cat_share = by_cat.index[0], by_cat.iloc[0] / by_cat.sum() * 100
top_cty, top_cty_share = by_cty.index[0], by_cty.iloc[0] / by_cty.sum() * 100
msg = (
    f"**{top_cat}** is the largest category with **{top_cat_share:.0f}%** of revenue. "
    f"**{top_cty}** contributes **{top_cty_share:.0f}%** of sales."
)
if len(by_month) >= 2:
    peak = by_month.idxmax()
    msg += f" Peak month: **{peak:%B %Y}** (£{by_month.max():,.0f})."
    if by_month.iloc[-1] < by_month.iloc[-2] * 0.7 and prev_k["rev"] >= 0:
        msg += " ⚠️ The last month in range fell more than 30% versus the month before (check if it is a partial month)."
(st.warning if top_cty_share > 85 else st.success)("💡 **Automated insight:** " + msg)

# ---------------- Visuals ----------------
left, right = st.columns(2)
trend = by_month.reset_index()
fig1 = px.line(trend, x="Month", y="Revenue", markers=True, title="Monthly revenue trend (GBP)")
fig1.update_layout(margin=dict(t=50, b=10))
left.plotly_chart(fig1, width="stretch")

fig2 = px.bar(by_cat.reset_index(), x="Revenue", y="Category", orientation="h",
              title="Revenue by product category (GBP)", color="Revenue", color_continuous_scale="Blues")
fig2.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False, margin=dict(t=50, b=10))
right.plotly_chart(fig2, width="stretch")

left2, right2 = st.columns(2)
cust = filtered.groupby("CustomerID").agg(Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"),
                                          Items=("Items", "sum"), Country=("Country", "first")).reset_index()
fig3 = px.scatter(cust, x="Orders", y="Revenue", size="Items", color="Country", hover_name="CustomerID",
                  log_y=True, title="Customers: order frequency vs revenue (bubble = items bought)")
fig3.update_layout(margin=dict(t=50, b=10), showlegend=False)
left2.plotly_chart(fig3, width="stretch")

heat = filtered.groupby(["Weekday", "Hour"])["Revenue"].sum().reset_index()
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
fig4 = px.density_heatmap(heat, x="Hour", y="Weekday", z="Revenue", histfunc="sum",
                          category_orders={"Weekday": days}, color_continuous_scale="Blues",
                          title="When customers buy: revenue by weekday and hour")
fig4.update_layout(margin=dict(t=50, b=10))
right2.plotly_chart(fig4, width="stretch")

top_c = by_cty.head(10).reset_index()
fig5 = px.bar(top_c, x="Country", y="Revenue", title="Top 10 countries by revenue (GBP)")
st.plotly_chart(fig5, width="stretch")

# ---------------- Data + download ----------------
with st.expander("Preview filtered data"):
    st.dataframe(filtered.drop(columns=["Month", "Weekday", "Hour"]).head(500), width="stretch")
st.download_button(
    "⬇️ Download filtered data (CSV)",
    filtered.drop(columns=["Month", "Weekday", "Hour"]).to_csv(index=False).encode("utf-8"),
    file_name="filtered_online_retail.csv",
    mime="text/csv",
)
st.caption(f"{len(filtered):,} rows shown. Dataset: Chen, D. (2015). Online Retail. UCI ML Repository, CC BY 4.0.")
