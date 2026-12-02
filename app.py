from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT=Path(__file__).resolve().parent; DATA=ROOT/"data"/"processed"
st.set_page_config(page_title="RetailPulse 360",page_icon="📊",layout="wide")
st.title("RetailPulse 360")
st.caption("Retail Business Intelligence & Customer Analytics")
needed=["fact_sales.csv","dim_product.csv","dim_country.csv","customer_rfm.csv"]
if not all((DATA/f).exists() for f in needed):
    st.warning("First run: python run_project.py --source sample"); st.stop()
sales=pd.read_csv(DATA/"fact_sales.csv",parse_dates=["InvoiceDate"])
products=pd.read_csv(DATA/"dim_product.csv")
rfm=pd.read_csv(DATA/"customer_rfm.csv")
summary=json.loads((DATA/"pipeline_summary.json").read_text())
st.sidebar.header("Filters")
lo,hi=sales.InvoiceDate.min().date(),sales.InvoiceDate.max().date()
dr=st.sidebar.date_input("Invoice date range",(lo,hi),min_value=lo,max_value=hi)
countries=["All"]+sorted(sales.Country.dropna().unique().tolist())
country=st.sidebar.selectbox("Country",countries)
d=sales.copy()
if isinstance(dr,(tuple,list)) and len(dr)==2:
    d=d[(d.InvoiceDate.dt.date>=dr[0])&(d.InvoiceDate.dt.date<=dr[1])]
if country!="All": d=d[d.Country==country]
rev=d.Revenue.sum(); orders=d.InvoiceNo.nunique(); cust=d.CustomerID.nunique()
a,b,c,e=st.columns(4)
a.metric("Sales Revenue",f"£{rev:,.0f}")
b.metric("Orders",f"{orders:,}")
c.metric("Customers",f"{cust:,}")
e.metric("Average Order Value",f"£{rev/orders:,.2f}" if orders else "£0")
t1,t2,t3,t4=st.tabs(["Executive Overview","Products","Customer Intelligence","Data Quality"])
with t1:
    st.subheader("Monthly sales revenue")
    trend=d.assign(YearMonth=d.InvoiceDate.dt.to_period("M").astype(str)).groupby("YearMonth",as_index=False).Revenue.sum()
    st.plotly_chart(px.line(trend,x="YearMonth",y="Revenue",markers=True),use_container_width=True)
    x,y=st.columns(2)
    with x:
      top=d.groupby("Country",as_index=False).Revenue.sum().nlargest(10,"Revenue")
      st.plotly_chart(px.bar(top,x="Revenue",y="Country",orientation="h",title="Top countries"),use_container_width=True)
    with y:
      wd=d.assign(Weekday=d.InvoiceDate.dt.day_name()).groupby("Weekday",as_index=False).Revenue.sum()
      st.plotly_chart(px.bar(wd,x="Weekday",y="Revenue",title="Revenue by weekday"),use_container_width=True)
with t2:
    p=d.groupby("StockCode",as_index=False).agg(Units=("Quantity","sum"),Revenue=("Revenue","sum"))
    p=p.merge(products[["StockCode","Description"]],on="StockCode",how="left")
    st.plotly_chart(px.bar(p.nlargest(15,"Revenue").sort_values("Revenue"),
      x="Revenue",y="Description",orientation="h",title="Top 15 products by revenue"),use_container_width=True)
    st.dataframe(p.sort_values("Revenue",ascending=False).head(30),use_container_width=True)
with t3:
    st.caption("RFM: Recency (days since last purchase), Frequency (orders), Monetary (sales value).")
    st.plotly_chart(px.scatter(rfm,x="Frequency",y="Monetary",color="Segment",
      hover_data=["CustomerID","Recency"],title="Customer segments"),use_container_width=True)
    st.dataframe(rfm.groupby("Segment").agg(Customers=("CustomerID","count"),
      AvgRecency=("Recency","mean"),AvgFrequency=("Frequency","mean"),
      AvgMonetary=("Monetary","mean")).round(2),use_container_width=True)
with t4:
    st.json(summary)
    st.write("Cleaning: cancellation invoices excluded; missing required fields, non-positive quantities/prices and duplicate rows removed.")
    st.info("Revenue = Quantity × UnitPrice. It is not profit because product costs are not supplied.")
