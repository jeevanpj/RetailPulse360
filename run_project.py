from pathlib import Path
import argparse, json
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

ROOT=Path(__file__).resolve().parent
RAW=ROOT/"data"/"raw"; OUT=ROOT/"data"/"processed"
RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)

def sample_data():
    p=RAW/"online_retail_sample.csv"
    if p.exists(): return pd.read_csv(p)
    rng=np.random.default_rng(42); n=12000
    products=rng.integers(1000,1250,n)
    df=pd.DataFrame({
      "InvoiceNo":[f"S{i//3:06d}" for i in range(n)],
      "StockCode":[f"P{x}" for x in products],
      "Description":[f"Sample Product {x}" for x in products],
      "Quantity":rng.integers(1,9,n),
      "InvoiceDate":pd.Timestamp("2023-01-01")+pd.to_timedelta(rng.integers(0,365,n),unit="D"),
      "UnitPrice":np.round(rng.uniform(3,180,n),2),
      "CustomerID":rng.integers(10000,11200,n),
      "Country":rng.choice(["United Kingdom","Germany","France","Spain","Netherlands"],n)})
    df.to_csv(p,index=False); return df

def load(source):
    if source=="sample": return sample_data()
    from ucimlrepo import fetch_ucirepo
    return fetch_ucirepo(id=352).data.original.copy()

def prepare(raw):
    aliases={"Invoice":"InvoiceNo","Price":"UnitPrice","Customer ID":"CustomerID"}
    df=raw.rename(columns={k:v for k,v in aliases.items() if k in raw.columns}).copy()
    required=["InvoiceNo","StockCode","Quantity","InvoiceDate","UnitPrice","CustomerID","Country"]
    missing=[c for c in required if c not in df.columns]
    if missing: raise ValueError(f"Missing columns: {missing}")
    if "Description" not in df: df["Description"]="Unknown"
    df=df[required+["Description"]]
    input_rows=len(df)
    df["InvoiceNo"]=df.InvoiceNo.astype(str); df["StockCode"]=df.StockCode.astype(str)
    df["Quantity"]=pd.to_numeric(df.Quantity,errors="coerce")
    df["UnitPrice"]=pd.to_numeric(df.UnitPrice,errors="coerce")
    df["InvoiceDate"]=pd.to_datetime(df.InvoiceDate,errors="coerce")
    df["CustomerID"]=pd.to_numeric(df.CustomerID,errors="coerce")
    df=df[~df.InvoiceNo.str.startswith("C",na=False)]
    df=df.dropna(subset=["Quantity","UnitPrice","InvoiceDate","CustomerID","Country"])
    df=df[(df.Quantity>0)&(df.UnitPrice>0)].drop_duplicates()
    df["CustomerID"]=df.CustomerID.astype("int64")
    df["Revenue"]=df.Quantity*df.UnitPrice
    fact=df[["InvoiceNo","InvoiceDate","CustomerID","StockCode","Quantity","UnitPrice","Revenue","Country"]]
    customer=df.groupby("CustomerID",as_index=False).agg(
      Country=("Country",lambda s:s.mode().iat[0] if not s.mode().empty else s.iloc[0]),
      FirstPurchase=("InvoiceDate","min"),LastPurchase=("InvoiceDate","max"),
      TransactionLines=("InvoiceNo","count"))
    product=df.groupby("StockCode",as_index=False).agg(
      Description=("Description","first"),UnitsSold=("Quantity","sum"),Revenue=("Revenue","sum"))
    country=df.groupby("Country",as_index=False).agg(
      Orders=("InvoiceNo","nunique"),Customers=("CustomerID","nunique"),Revenue=("Revenue","sum"))
    dates=pd.DataFrame({"Date":pd.date_range(df.InvoiceDate.min().normalize(),df.InvoiceDate.max().normalize())})
    dates["Year"]=dates.Date.dt.year; dates["Quarter"]="Q"+dates.Date.dt.quarter.astype(str)
    dates["MonthNo"]=dates.Date.dt.month; dates["Month"]=dates.Date.dt.strftime("%B")
    dates["YearMonth"]=dates.Date.dt.strftime("%Y-%m"); dates["DayName"]=dates.Date.dt.day_name()
    dates["WeekdayNo"]=dates.Date.dt.dayofweek+1
    snapshot=df.InvoiceDate.max().normalize()+pd.Timedelta(days=1)
    rfm=df.groupby("CustomerID").agg(LastPurchase=("InvoiceDate","max"),
       Frequency=("InvoiceNo","nunique"),Monetary=("Revenue","sum")).reset_index()
    rfm["Recency"]=(snapshot-rfm.LastPurchase).dt.days
    X=rfm[["Recency","Frequency","Monetary"]].copy()
    X["Frequency"]=np.log1p(X.Frequency); X["Monetary"]=np.log1p(X.Monetary)
    k=min(4,len(rfm))
    if k>1:
      rfm["Cluster"]=KMeans(n_clusters=k,random_state=42,n_init=10).fit_predict(StandardScaler().fit_transform(X))
    else: rfm["Cluster"]=0
    rfm["Segment"]="Segment "+(rfm.Cluster+1).astype(str)
    tables={"fact_sales.csv":fact,"dim_customer.csv":customer,"dim_product.csv":product,
      "dim_country.csv":country,"dim_date.csv":dates,"customer_rfm.csv":rfm.drop(columns=["Cluster"])}
    for name,table in tables.items(): table.to_csv(OUT/name,index=False)
    summary={"input_rows":int(input_rows),"clean_rows":int(len(df)),
      "removed_rows":int(input_rows-len(df)),"customers":int(df.CustomerID.nunique()),
      "products":int(df.StockCode.nunique()),"orders":int(df.InvoiceNo.nunique()),
      "revenue":round(float(df.Revenue.sum()),2),"date_min":str(df.InvoiceDate.min()),
      "date_max":str(df.InvoiceDate.max())}
    (OUT/"pipeline_summary.json").write_text(json.dumps(summary,indent=2))
    print("Pipeline complete. Tables saved in data/processed/")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--source",choices=["sample","uci"],default="sample")
    args=parser.parse_args()
    try: prepare(load(args.source))
    except Exception as e:
      raise SystemExit(f"Pipeline failed: {e}")
