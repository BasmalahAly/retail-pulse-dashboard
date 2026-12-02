from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / "data" / "source" / "online_retail.csv"
output = ROOT / "data" / "online_retail_clean.csv"
if not source.exists():
    raise FileNotFoundError(f"Place the UCI source CSV at {source}")
df = pd.read_csv(source, encoding="utf-8-sig", dtype={"InvoiceNo":"string", "StockCode":"string", "Description":"string", "CustomerID":"string", "Country":"string"})
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], format="%m/%d/%Y %H:%M", errors="coerce")
df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
df = df.loc[~df["InvoiceNo"].str.startswith("C", na=False) & df["CustomerID"].notna() & df["Description"].notna() & df["InvoiceDate"].notna() & (df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
df["Revenue"] = (df["Quantity"] * df["UnitPrice"]).round(2)
df.to_csv(output, index=False, date_format="%Y-%m-%d %H:%M:%S")
print(f"Wrote {len(df):,} clean purchase lines to {output}")
