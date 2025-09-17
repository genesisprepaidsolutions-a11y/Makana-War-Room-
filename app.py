
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Marcus Water Dashboard", layout="wide")

@st.cache_data
def load_data(path="cleaned_data.csv"):
    df = pd.read_csv(path)
    # Ensure correct dtypes
    numeric_cols = ["Total Vend", "Total Vend month end", "Total sales per Ward", "Bulk Ward Vend"]
    for c in numeric_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    # Standardize flags
    for flag in ["Leak","Tamper","Valve"]:
        if flag in df.columns:
            df[flag] = df[flag].astype(str).str.upper().fillna("")
    return df

df = load_data("cleaned_data.csv")

# -- Sidebar filters
st.sidebar.header("Filters")
wards = ["All"] + sorted(df["Ward"].dropna().unique().astype(str).tolist())
zones = ["All"]
if "Zone" in df.columns:
    zones = ["All"] + sorted(df["Zone"].dropna().unique().astype(str).tolist())

ward_sel = st.sidebar.selectbox("Ward", wards)
zone_sel = st.sidebar.selectbox("Zone", zones)
leak_sel = st.sidebar.selectbox("Leak", ["All", "Y", "N"])
tamper_sel = st.sidebar.selectbox("Tamper", ["All", "Y", "N"])

# Apply filters
dff = df.copy()
if ward_sel != "All":
    dff = dff[dff["Ward"].astype(str) == ward_sel]
if zone_sel != "All":
    dff = dff[dff["Zone"].astype(str) == zone_sel]
if "Leak" in dff.columns and leak_sel != "All":
    dff = dff[dff["Leak"].astype(str) == leak_sel]
if "Tamper" in dff.columns and tamper_sel != "All":
    dff = dff[dff["Tamper"].astype(str) == tamper_sel]

# -- KPIs
total_sales = dff["Total sales per Ward"].sum() if "Total sales per Ward" in dff.columns else 0
total_vend = dff["Total Vend"].sum() if "Total Vend" in dff.columns else 0
total_bulk = dff["Bulk Ward Vend"].sum() if "Bulk Ward Vend" in dff.columns else 0
total_leaks = int((dff["Leak"].astype(str) == "Y").sum()) if "Leak" in dff.columns else 0
total_tampers = int((dff["Tamper"].astype(str) == "Y").sum()) if "Tamper" in dff.columns else 0

k1, k2, k3, k4, k5 = st.columns([1.5,1.5,1.5,1,1])
k1.metric("Total Sales", f"R {total_sales:,.0f}")
k2.metric("Total Vend", f"{total_vend:,.0f}")
k3.metric("Bulk Ward Vend", f"{total_bulk:,.0f}")
# color-coded for issues
k4.metric("Leaks (Y)", f"{total_leaks}", delta=None)
k5.metric("Tampers (Y)", f"{total_tampers}", delta=None)

st.markdown("---")

# -- Charts row
c1, c2 = st.columns((2,1))

# Sales per Ward bar chart
if "Total sales per Ward" in df.columns:
    sales_by_ward = dff.groupby("Ward", dropna=False)["Total sales per Ward"].sum().reset_index()
    sales_by_ward["Ward"] = sales_by_ward["Ward"].astype(str)
    fig = px.bar(sales_by_ward, x="Ward", y="Total sales per Ward", title="Total Sales per Ward", text_auto=True)
    c1.plotly_chart(fig, use_container_width=True)
else:
    c1.info("No 'Total sales per Ward' data available.")

# Leak vs Tamper pie charts
pie_data = {}
if "Leak" in dff.columns:
    pie_data["Leak"] = dff["Leak"].value_counts().rename_axis("Leak").reset_index(name="count")
if "Tamper" in dff.columns:
    pie_data["Tamper"] = dff["Tamper"].value_counts().rename_axis("Tamper").reset_index(name="count")

for key, pdata in pie_data.items():
    fig = px.pie(pdata, names=pdata.columns[0], values="count", title=f"{key} Distribution", hole=0.4)
    c2.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Vend vs Month-end stacked bar
if "Total Vend" in df.columns and "Total Vend month end" in df.columns:
    vend_cmp = dff.groupby("Ward", dropna=False)[["Total Vend","Total Vend month end"]].sum().reset_index()
    vend_cmp["Ward"] = vend_cmp["Ward"].astype(str)
    fig2 = px.bar(vend_cmp, x="Ward", y=["Total Vend","Total Vend month end"], title="Vend vs Month-End Vend (per Ward)")
    st.plotly_chart(fig2, use_container_width=True)
else:
    st.info("No Vend comparison data available.")

st.markdown("---")

# Interactive searchable table
st.subheader("Accounts Table")
show_cols = df.columns.tolist()
st.dataframe(dff[show_cols], use_container_width=True)

st.markdown("---")
st.caption("Dashboard generated from the provided Excel data. For deployment: requirements.txt included.")
