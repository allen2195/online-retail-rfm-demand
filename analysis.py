"""Which customers keep a shop alive? RFM and demand patterns.

Data: UCI Online Retail (id 352), transactions for a UK based non-store
online retailer, 1 Dec 2010 to 9 Dec 2011. CC BY 4.0.
Download: https://archive.ics.uci.edu/dataset/352/online+retail
Save the spreadsheet as data/online_retail.xlsx, then run this script.
Outputs summary CSVs in data/ and charts in charts/.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).parent
DATA = BASE / "data"
CHARTS = BASE / "charts"

df = pd.read_excel(DATA / "online_retail.xlsx")
raw_rows = len(df)
df["InvoiceNo"] = df["InvoiceNo"].astype(str)
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

cancelled = df["InvoiceNo"].str.startswith("C")
returns = df["Quantity"] <= 0
bad_price = df["UnitPrice"] <= 0
clean = df[~cancelled & ~returns & ~bad_price].copy()
clean["Revenue"] = clean["Quantity"] * clean["UnitPrice"]

print(f"Raw rows: {raw_rows:,}")
print(f"Cancelled invoices removed: {cancelled.sum():,}")
print(f"Non-positive quantity rows removed: {(~cancelled & returns).sum():,}")
print(f"Non-positive price rows removed: {(~cancelled & ~returns & bad_price).sum():,}")
print(f"Clean rows: {len(clean):,}")
print(f"Total revenue (GBP): {clean['Revenue'].sum():,.0f}")
print(f"Orders: {clean['InvoiceNo'].nunique():,}")
print(f"Date range: {clean['InvoiceDate'].min().date()} to {clean['InvoiceDate'].max().date()}")

# Monthly demand (Dec 2011 is partial, to 9 Dec)
monthly = (clean.set_index("InvoiceDate").resample("M")
           .agg(revenue=("Revenue", "sum"), orders=("InvoiceNo", "nunique")))
monthly.to_csv(DATA / "monthly_revenue.csv")
full_months = monthly.iloc[:-1]  # drop partial Dec 2011
peak = full_months["revenue"].idxmax()
print(f"Peak full month: {peak:%B %Y} at GBP {full_months.loc[peak, 'revenue']:,.0f}")

# Top products (exclude postage and manual adjustment codes such as DOT, POST, M)
products = clean[clean["StockCode"].astype(str).str[0].str.isdigit()]
top_products = (products.groupby(["StockCode", "Description"], as_index=False)
                .agg(revenue=("Revenue", "sum"), quantity=("Quantity", "sum"))
                .sort_values("revenue", ascending=False))
top_products.head(20).to_csv(DATA / "top_products.csv", index=False)
top10_share = top_products.head(10)["revenue"].sum() / clean["Revenue"].sum() * 100
print(f"Top 10 products share of revenue: {top10_share:.1f}%")
print(top_products.head(5).to_string(index=False))

# Weekday demand
clean["Weekday"] = clean["InvoiceDate"].dt.day_name()
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
weekday = clean.groupby("Weekday")["Revenue"].sum().reindex(order)
weekday.to_csv(DATA / "weekday_revenue.csv")
print(f"Top weekday: {weekday.idxmax()} (GBP {weekday.max():,.0f})")

# RFM segmentation (customers with an ID only)
cust = clean.dropna(subset=["CustomerID"]).copy()
snapshot = cust["InvoiceDate"].max() + pd.Timedelta(days=1)
rfm = cust.groupby("CustomerID").agg(
    recency=("InvoiceDate", lambda s: (snapshot - s.max()).days),
    frequency=("InvoiceNo", "nunique"),
    monetary=("Revenue", "sum"),
)
for col in ["recency", "frequency", "monetary"]:
    score = pd.qcut(rfm[col].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    # Lower recency (bought recently) is better, so flip that score.
    rfm[col[0].upper()] = 6 - score if col == "recency" else score

def segment(row):
    if row.R >= 4 and row.F >= 4:
        return "Champions"
    if row.R >= 3 and row.F >= 3:
        return "Loyal"
    if row.R >= 4:
        return "New / promising"
    if row.R <= 2 and row.F >= 3:
        return "At risk"
    if row.R == 1:
        return "Lost"
    return "Needs attention"

rfm["segment"] = rfm.apply(segment, axis=1)
segments = (rfm.groupby("segment")
            .agg(customers=("monetary", "size"), revenue=("monetary", "sum"),
                 avg_orders=("frequency", "mean"), avg_spend=("monetary", "mean"))
            .sort_values("revenue", ascending=False))
segments["revenue_share_pct"] = segments["revenue"] / segments["revenue"].sum() * 100
segments["customer_share_pct"] = segments["customers"] / segments["customers"].sum() * 100
segments.round(2).to_csv(DATA / "rfm_segments.csv")
print(f"Customers with ID: {len(rfm):,} "
      f"({cust['Revenue'].sum() / clean['Revenue'].sum() * 100:.1f}% of revenue)")
print(segments.round(1).to_string())

champ = segments.loc["Champions"]
print(f"Champions: {champ['customer_share_pct']:.1f}% of customers, "
      f"{champ['revenue_share_pct']:.1f}% of identified revenue")

# Charts
plt.figure(figsize=(9, 4.5))
plt.plot(monthly.index, monthly["revenue"] / 1000, marker="o", color="#1e3a8a")
plt.ylabel("Revenue (GBP thousands)")
plt.title("Monthly revenue, Dec 2010 to Dec 2011 (Dec 2011 partial)")
plt.xticks(rotation=45, ha="right"); plt.tight_layout()
plt.savefig(CHARTS / "monthly_revenue.png", dpi=150); plt.close()

plt.figure(figsize=(9, 4.5))
s = segments.sort_values("revenue_share_pct")
plt.barh(s.index, s["revenue_share_pct"], color="#1e3a8a")
plt.xlabel("Share of identified customer revenue (%)")
plt.title("Revenue share by RFM segment")
plt.tight_layout(); plt.savefig(CHARTS / "rfm_segment_revenue.png", dpi=150); plt.close()

plt.figure(figsize=(9, 5))
t = top_products.head(10).iloc[::-1]
labels = t["Description"].fillna(t["StockCode"]).str.slice(0, 32)
plt.barh(labels, t["revenue"] / 1000, color="#1e3a8a")
plt.xlabel("Revenue (GBP thousands)")
plt.title("Top 10 products by revenue")
plt.tight_layout(); plt.savefig(CHARTS / "top10_products.png", dpi=150); plt.close()
print("Charts and summary CSVs written.")
