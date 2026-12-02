import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "online_retail_clean.csv"

st.set_page_config(page_title="Retail Pulse | Sales Intelligence", page_icon="🛍️", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
:root { --ink:#392b3d; --muted:#847984; --line:#eadfd5; --paper:#f7f1e8; --card:#fffdf9; --terracotta:#bd644e; --sage:#718b73; --plum:#554157; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:radial-gradient(ellipse at 8% 0%,#fbf3e7 0%,transparent 38%),linear-gradient(180deg,#f7f1e8 0%,#f5eee7 100%); color:var(--ink); }
h1,h2,h3 { font-family:'Manrope',sans-serif; letter-spacing:-.035em; color:var(--ink); }
.block-container { padding-top:2rem; max-width:1500px; }
[data-testid="stSidebar"] { background:#fdf9f3; border-right:1px solid var(--line); }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 { color:var(--plum); }
[data-testid="stMetric"] { background:var(--card); border:1px solid var(--line); border-radius:18px; padding:18px 20px; box-shadow:0 8px 24px rgba(73,48,55,.045); }
[data-testid="stMetricLabel"] { color:var(--muted); font-weight:600; }
[data-testid="stMetricValue"] { color:var(--ink); font-family:'Manrope',sans-serif; }
[data-testid="stMetricDelta"] { font-size:.83rem; }
[data-testid="stPlotlyChart"] { background:var(--card); border:1px solid var(--line); border-radius:18px; padding:12px; box-shadow:0 8px 24px rgba(73,48,55,.04); }
.eyebrow { color:#f1c9a9; text-transform:uppercase; letter-spacing:.13em; font-size:.73rem; font-weight:700; }
.hero { background:linear-gradient(115deg,#3c3044 0%,#72515b 58%,#bd644e 100%); border-radius:24px; padding:30px 34px; color:#fff; margin-bottom:22px; box-shadow:0 16px 35px rgba(82,52,63,.15); }
.hero h1 { color:#fff; font-size:2rem; margin:.25rem 0 .35rem; }
.hero p { color:#f4e7df; margin:0; }
.insight { background:#f4e8dc; border-left:4px solid var(--terracotta); padding:15px 18px; border-radius:10px; color:#493943; margin:.5rem 0 1rem; }
.small-note { color:var(--muted); font-size:.82rem; }
button[kind="primary"], .stDownloadButton button { border-radius:11px; }
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner="Loading and preparing retail transactions…")
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["InvoiceDate"], dtype={"InvoiceNo":"string", "StockCode":"string", "CustomerID":"string", "Country":"string"})
    df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["YearMonth"] = df["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    df["Weekday"] = df["InvoiceDate"].dt.day_name()
    df["Hour"] = df["InvoiceDate"].dt.hour
    orders_per_customer = df.groupby("CustomerID")["InvoiceNo"].transform("nunique")
    df["CustomerType"] = orders_per_customer.gt(1).map({True:"Returning", False:"First-time"})
    return df.dropna(subset=["InvoiceDate", "Revenue", "Quantity", "Country"])

if not DATA_PATH.exists():
    st.error("The retail dataset is missing. Restore `data/online_retail_clean.csv` from the project files.")
    st.stop()

try:
    data = load_data(str(DATA_PATH))
except Exception as exc:
    st.error(f"Could not load the retail dataset: {exc}")
    st.stop()

st.sidebar.markdown("### 🛍️ Retail Pulse")
st.sidebar.caption("Shape the view with your filters")
st.sidebar.markdown("---")
min_date, max_date = data["InvoiceDate"].dt.date.min(), data["InvoiceDate"].dt.date.max()
date_range = st.sidebar.date_input("Invoice date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
country_options = sorted(data["Country"].dropna().unique().tolist())
selected_countries = st.sidebar.multiselect("Markets", country_options, default=[] , help="Leave empty to include every market.")
product_search = st.sidebar.text_input("Product name", placeholder="Try: candle, bag, heart")
customer_types = ["First-time", "Returning"]
selected_customer_types = st.sidebar.multiselect("Customer type", customer_types, default=customer_types)
weekday_options = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
selected_weekdays = st.sidebar.multiselect("Day of week", weekday_options, default=weekday_options)
selected_hours = st.sidebar.slider("Order hour", min_value=0, max_value=23, value=(0, 23), format="%d:00")

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = end_date = date_range
mask = data["InvoiceDate"].dt.date.between(start_date, end_date)
if selected_countries:
    mask &= data["Country"].isin(selected_countries)
if product_search.strip():
    mask &= data["Description"].str.contains(product_search.strip(), case=False, na=False, regex=False)
if selected_customer_types:
    mask &= data["CustomerType"].isin(selected_customer_types)
if selected_weekdays:
    mask &= data["Weekday"].isin(selected_weekdays)
mask &= data["Hour"].between(selected_hours[0], selected_hours[1])
filtered = data.loc[mask].copy()

st.markdown(f"""
<div class="hero"><div class="eyebrow">Sales intelligence · UCI Online Retail</div>
<h1>Retail Pulse</h1><p>Understand what sells, where customers shop, and how performance changes over time.</p></div>
""", unsafe_allow_html=True)

if filtered.empty:
    st.info("No transactions match these filters. Try widening the date range, selecting another market, or clearing the product search.")
    st.stop()

# Calculate comparison against the immediately preceding period of equal duration.
period_days = (end_date - start_date).days + 1
prior_start = pd.Timestamp(start_date) - pd.Timedelta(days=period_days)
prior_end = pd.Timestamp(start_date) - pd.Timedelta(seconds=1)
prior_mask = data["InvoiceDate"].between(prior_start, prior_end)
if selected_countries:
    prior_mask &= data["Country"].isin(selected_countries)
if product_search.strip():
    prior_mask &= data["Description"].str.contains(product_search.strip(), case=False, na=False, regex=False)
if selected_customer_types:
    prior_mask &= data["CustomerType"].isin(selected_customer_types)
if selected_weekdays:
    prior_mask &= data["Weekday"].isin(selected_weekdays)
prior_mask &= data["Hour"].between(selected_hours[0], selected_hours[1])
prior = data.loc[prior_mask]
revenue = filtered["Revenue"].sum()
prior_revenue = prior["Revenue"].sum()
orders = filtered["InvoiceNo"].nunique()
prior_orders = prior["InvoiceNo"].nunique()
customers = filtered["CustomerID"].nunique()
prior_customers = prior["CustomerID"].nunique()
aov = revenue / orders if orders else 0
prior_aov = prior_revenue / prior_orders if prior_orders else 0
units = filtered["Quantity"].sum()

def pct_delta(current, previous):
    if previous == 0:
        return None
    return f"{(current-previous)/previous*100:+.1f}% vs prior period"

st.markdown(f"<p class='small-note'>Showing {start_date:%d %b %Y} – {end_date:%d %b %Y} · {len(filtered):,} purchase lines · comparison uses the previous {period_days} days</p>", unsafe_allow_html=True)
k1,k2,k3,k4,k5 = st.columns(5)
k1.metric("Net sales", f"£{revenue:,.0f}", pct_delta(revenue,prior_revenue))
k2.metric("Orders", f"{orders:,}", pct_delta(orders,prior_orders))
k3.metric("Customers", f"{customers:,}", pct_delta(customers,prior_customers))
k4.metric("Average order", f"£{aov:,.2f}", pct_delta(aov,prior_aov))
k5.metric("Units sold", f"{units:,.0f}")

st.markdown("### Performance overview")
left,right = st.columns([1.55,1])
with left:
    monthly = filtered.groupby("YearMonth",as_index=False).agg(Sales=("Revenue","sum"),Orders=("InvoiceNo","nunique"))
    fig=px.area(monthly,x="YearMonth",y="Sales",markers=True,title="Sales trend by month",color_discrete_sequence=["#bd644e"])
    fig.update_traces(fill="tozeroy",fillcolor="rgba(189,100,78,.13)",line=dict(width=3))
    fig.update_layout(yaxis_title="Sales (£)",xaxis_title="",hovermode="x unified",margin=dict(l=15,r=15,t=55,b=10),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#fffdf9",font_color="#392b3d")
    fig.update_xaxes(showgrid=False); fig.update_yaxes(gridcolor="#eee5dc",tickprefix="£",zeroline=False)
    st.plotly_chart(fig,use_container_width=True)
with right:
    countries=filtered.groupby("Country",as_index=False).agg(Sales=("Revenue","sum"),Orders=("InvoiceNo","nunique")).sort_values("Sales",ascending=False).head(10).sort_values("Sales")
    fig=px.bar(countries,x="Sales",y="Country",orientation="h",title="Top markets by sales",color="Sales",color_continuous_scale=["#ead9c8","#a64f4b"],hover_data={"Orders":True,"Sales":":,.2f"})
    fig.update_layout(coloraxis_showscale=False,xaxis_title="Sales (£)",yaxis_title="",margin=dict(l=8,r=10,t=55,b=10),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#fffdf9",font_color="#392b3d")
    fig.update_xaxes(gridcolor="#eee5dc",tickprefix="£"); fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig,use_container_width=True)

middle,left2,right2=st.columns([1.1,1,1])
with middle:
    products=filtered.groupby("Description",as_index=False).agg(Sales=("Revenue","sum"),Units=("Quantity","sum")).nlargest(10,"Sales").sort_values("Sales")
    fig=px.bar(products,x="Sales",y="Description",orientation="h",title="Best-selling products by revenue",color_discrete_sequence=["#718b73"],hover_data={"Units":True,"Sales":":,.2f"})
    fig.update_layout(xaxis_title="Sales (£)",yaxis_title="",margin=dict(l=8,r=10,t=55,b=10),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#fffdf9",font_color="#392b3d")
    fig.update_xaxes(gridcolor="#eee5dc",tickprefix="£");fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig,use_container_width=True)
with left2:
    relation=filtered.groupby("Country",as_index=False).agg(Sales=("Revenue","sum"),Orders=("InvoiceNo","nunique"),Customers=("CustomerID","nunique")).nlargest(80,"Sales")
    fig=px.scatter(relation,x="Orders",y="Sales",size="Customers",color="Customers",hover_name="Country",title="Market scale: orders vs sales",color_continuous_scale=["#e9d7bd","#718b73"],size_max=42)
    fig.update_layout(xaxis_title="Orders",yaxis_title="Sales (£)",margin=dict(l=12,r=12,t=55,b=10),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#fffdf9",font_color="#392b3d")
    fig.update_xaxes(gridcolor="#eee5dc");fig.update_yaxes(gridcolor="#eee5dc",tickprefix="£")
    st.plotly_chart(fig,use_container_width=True)
with right2:
    weekday_order=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    heat=filtered.groupby(["Weekday","Hour"],as_index=False).agg(Orders=("InvoiceNo","nunique"))
    heat["Weekday"]=pd.Categorical(heat["Weekday"],categories=weekday_order,ordered=True)
    pivot=heat.pivot(index="Weekday",columns="Hour",values="Orders").fillna(0)
    fig=px.imshow(pivot,aspect="auto",color_continuous_scale="YlOrBr",title="When orders happen",labels=dict(x="Hour of day",y="Weekday",color="Orders"))
    fig.update_layout(margin=dict(l=12,r=10,t=55,b=10),paper_bgcolor="rgba(0,0,0,0)",font_color="#392b3d")
    st.plotly_chart(fig,use_container_width=True)

# Plain-language callout from the active filter context.
peak_month=monthly.loc[monthly["Sales"].idxmax()] if not monthly.empty else None
peak_market=countries.iloc[-1] if not countries.empty else None
peak_product=products.iloc[-1] if not products.empty else None
if peak_month is not None and peak_market is not None and peak_product is not None:
    st.markdown(f"<div class='insight'><b>✨ Automated insight</b><br>{peak_month['YearMonth']:%B %Y} was the strongest month at <b>£{peak_month['Sales']:,.0f}</b>. <b>{peak_market['Country']}</b> led the visible markets with £{peak_market['Sales']:,.0f}, while <b>{peak_product['Description'].title()}</b> was the top product at £{peak_product['Sales']:,.0f}.</div>",unsafe_allow_html=True)

st.markdown("### Filtered transactions")
show_cols=["InvoiceNo","InvoiceDate","CustomerID","Country","StockCode","Description","Quantity","UnitPrice","Revenue"]
st.dataframe(filtered[show_cols].sort_values("InvoiceDate",ascending=False).head(500),use_container_width=True,hide_index=True)
csv_bytes=filtered[show_cols].to_csv(index=False).encode("utf-8-sig")
st.download_button("⬇ Download all filtered rows as CSV",data=csv_bytes,file_name="retail_pulse_filtered.csv",mime="text/csv",use_container_width=False)
st.markdown("<p class='small-note'>Source: UCI Machine Learning Repository, Online Retail (Chen, 2015). Sales are calculated as quantity × unit price in GBP. Cancellations and invalid or incomplete purchase lines are excluded.</p>",unsafe_allow_html=True)
