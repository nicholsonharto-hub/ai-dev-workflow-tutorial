import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Sales Dashboard", page_icon="📊", layout="wide")

# ── Data loading ─────────────────────────────────────────────────────────────

@st.cache_data
def load_data() -> pd.DataFrame:
    path = Path(__file__).parent / "data" / "sales_data.csv"
    df = pd.read_csv(path, parse_dates=["date"])
    return df

df_all = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────

st.sidebar.header("Filters")

min_date = df_all["date"].min().date()
max_date = df_all["date"].max().date()
date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

# Handle case where user hasn't finished picking the end date yet
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

all_categories = sorted(df_all["category"].unique())
selected_categories = st.sidebar.multiselect(
    "Category",
    options=all_categories,
    default=all_categories,
)

# ── Apply filters ─────────────────────────────────────────────────────────────

mask = (
    (df_all["date"].dt.date >= start_date)
    & (df_all["date"].dt.date <= end_date)
    & (df_all["category"].isin(selected_categories if selected_categories else all_categories))
)
df = df_all[mask].copy()

# ── Header ────────────────────────────────────────────────────────────────────

st.title("📊 Sales Analytics Dashboard")
st.caption(
    f"Showing **{len(df):,}** orders · "
    f"{start_date.strftime('%b %d, %Y')} – {end_date.strftime('%b %d, %Y')}"
)

# ── KPI row ───────────────────────────────────────────────────────────────────

total_revenue = df["revenue"].sum()
total_orders = len(df)
avg_order_value = total_revenue / total_orders if total_orders else 0
top_category = (
    df.groupby("category")["revenue"].sum().idxmax() if not df.empty else "—"
)

# Compute deltas vs prior period of equal length for context
period_days = (end_date - start_date).days or 1
prior_start = start_date - pd.Timedelta(days=period_days)
prior_end = start_date - pd.Timedelta(days=1)
df_prior = df_all[
    ((df_all["date"].dt.date >= (prior_start.date() if hasattr(prior_start, "date") else prior_start)) &
     (df_all["date"].dt.date <= (prior_end.date() if hasattr(prior_end, "date") else prior_end)) &
     (df_all["category"].isin(selected_categories if selected_categories else all_categories)))
]
prior_revenue = df_prior["revenue"].sum()
revenue_delta = total_revenue - prior_revenue

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"${total_revenue:,.0f}", delta=f"${revenue_delta:+,.0f} vs prior period")
col2.metric("Total Orders", f"{total_orders:,}")
col3.metric("Avg Order Value", f"${avg_order_value:,.2f}")
col4.metric("Top Category", top_category)

st.divider()

# ── Charts ────────────────────────────────────────────────────────────────────

left, right = st.columns([2, 1])

# Line chart — daily revenue trend
with left:
    st.subheader("Revenue Trend")
    daily = df.groupby("date")["revenue"].sum().reset_index()
    fig_line = px.line(
        daily, x="date", y="revenue",
        labels={"date": "Date", "revenue": "Revenue ($)"},
        color_discrete_sequence=["#636EFA"],
    )
    fig_line.update_layout(margin=dict(t=10, b=0), hovermode="x unified")
    st.plotly_chart(fig_line, use_container_width=True)

# Pie / donut chart — revenue share by category
with right:
    st.subheader("Revenue by Category")
    cat_rev = df.groupby("category")["revenue"].sum().reset_index()
    fig_pie = px.pie(
        cat_rev, names="category", values="revenue",
        hole=0.45,
        color_discrete_sequence=px.colors.qualitative.Plotly,
    )
    fig_pie.update_layout(margin=dict(t=10, b=0), showlegend=True, legend=dict(orientation="h"))
    st.plotly_chart(fig_pie, use_container_width=True)

left2, right2 = st.columns(2)

# Bar chart — revenue by category
with left2:
    st.subheader("Revenue by Category")
    cat_sorted = cat_rev.sort_values("revenue", ascending=True)
    fig_cat = px.bar(
        cat_sorted, x="revenue", y="category", orientation="h",
        labels={"revenue": "Revenue ($)", "category": ""},
        color="revenue",
        color_continuous_scale="Blues",
    )
    fig_cat.update_layout(margin=dict(t=10, b=0), coloraxis_showscale=False)
    st.plotly_chart(fig_cat, use_container_width=True)

# Bar chart — revenue by region
with right2:
    st.subheader("Revenue by Region")
    region_rev = df.groupby("region")["revenue"].sum().reset_index().sort_values("revenue", ascending=True)
    fig_reg = px.bar(
        region_rev, x="revenue", y="region", orientation="h",
        labels={"revenue": "Revenue ($)", "region": ""},
        color="revenue",
        color_continuous_scale="Greens",
    )
    fig_reg.update_layout(margin=dict(t=10, b=0), coloraxis_showscale=False)
    st.plotly_chart(fig_reg, use_container_width=True)

# ── Summary Insights ──────────────────────────────────────────────────────────

st.divider()
st.subheader("Summary Insights")

if df.empty:
    st.warning("No data matches the current filters.")
else:
    best_cat = df.groupby("category")["revenue"].sum().idxmax()
    best_cat_rev = df.groupby("category")["revenue"].sum().max()
    best_region = df.groupby("region")["revenue"].sum().idxmax()
    best_region_rev = df.groupby("region")["revenue"].sum().max()
    peak_date = df.groupby("date")["revenue"].sum().idxmax()
    peak_rev = df.groupby("date")["revenue"].sum().max()

    insights = [
        f"**{best_cat}** is the top-performing category with **${best_cat_rev:,.0f}** in revenue.",
        f"**{best_region}** is the strongest region, generating **${best_region_rev:,.0f}**.",
        f"Peak revenue day was **{peak_date.strftime('%B %d, %Y')}** with **${peak_rev:,.0f}**.",
    ]

    # Month-over-month change if range spans ≥ 2 months
    df["month"] = df["date"].dt.to_period("M")
    monthly = df.groupby("month")["revenue"].sum()
    if len(monthly) >= 2:
        last_month = monthly.iloc[-1]
        prev_month = monthly.iloc[-2]
        mom_pct = ((last_month - prev_month) / prev_month * 100) if prev_month else 0
        direction = "up" if mom_pct >= 0 else "down"
        insights.append(
            f"Revenue trended **{direction} {abs(mom_pct):.1f}%** from "
            f"{monthly.index[-2]} to {monthly.index[-1]}."
        )

    for insight in insights:
        st.markdown(f"- {insight}")

# ── Raw data preview ──────────────────────────────────────────────────────────

with st.expander("View raw data"):
    st.dataframe(
        df.drop(columns=["month"], errors="ignore").sort_values("date", ascending=False),
        use_container_width=True,
        height=300,
    )
