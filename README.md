# Which customers keep a shop alive?

**Headline finding: the top RFM segment (Champions) is 25.8% of identified customers but brings in 65.9% of identified revenue. Demand also peaks hard before Christmas, with November 2011 revenue of GBP 1,509,496, about 2.9 times February 2011.**

## Question
Which customers drive repeat revenue, which products drive demand, and when does demand peak across the year?

## Data
- UCI Machine Learning Repository, Online Retail, dataset id 352, DOI https://doi.org/10.24432/C5BW33
- Every transaction for a UK based, non-store online retailer selling giftware, 1 Dec 2010 to 9 Dec 2011
- 541,909 rows, CC BY 4.0, no login needed
- Download from https://archive.ics.uci.edu/dataset/352/online+retail and save the spreadsheet as `data/online_retail.xlsx` (not committed here, it is 23 MB)

## Method
1. Cleaned the data and reported every removal: 9,288 cancelled invoice rows, 1,336 non-positive quantity rows and 1,181 non-positive price rows removed, leaving 530,104 rows, 19,960 orders and GBP 10,666,685 revenue.
2. Monthly revenue and order counts, treating Dec 2011 as a partial month (to 9 Dec).
3. Top products by revenue, excluding postage and manual adjustment codes such as DOT, POST and M.
4. RFM segmentation for the 4,338 customers with a CustomerID (83.5% of revenue): Recency, Frequency and Monetary value scored 1 to 5, grouped into Champions, Loyal, New / promising, At risk, Needs attention and Lost.
5. Revenue by weekday.

## Findings
- Champions: 1,121 customers (25.8%), GBP 5,871,962 (65.9% of identified revenue), averaging 10.1 orders and GBP 5,238 spend each.
- Loyal customers add another 15.5% of identified revenue, so Champions plus Loyal are 44.7% of customers and 81.4% of identified revenue.
- At risk customers (frequent buyers who have not bought recently) are 15.2% of customers and 9.3% of identified revenue, the clearest win-back target.
- Demand is seasonal: revenue climbs from GBP 758,000 in Aug 2011 to GBP 1,059,000 in Sep, GBP 1,155,000 in Oct and GBP 1,509,000 in Nov. A demand plan that staffs and stocks flat across the year would miss the peak.
- Thursday is the biggest weekday at GBP 2,203,161 across the year.
- The top 10 products bring in only 9.1% of revenue, so demand is spread across a long tail. The top product is REGENCY CAKESTAND 3 TIER at GBP 174,485.

## Charts
- `charts/monthly_revenue.png`: monthly revenue with the pre-Christmas peak
- `charts/rfm_segment_revenue.png`: revenue share by RFM segment
- `charts/top10_products.png`: top 10 products by revenue

Summary tables are in `data/`: `monthly_revenue.csv`, `rfm_segments.csv`, `top_products.csv`, `weekday_revenue.csv`.

## How to run
```bash
pip install -r requirements.txt
# download the data as above into data/online_retail.xlsx
python analysis.py
```

## Limitations
- Many customers are wholesalers and most sales are UK based, so this is not a typical consumer shop.
- 16.5% of revenue has no CustomerID and is excluded from the RFM part.
- RFM scores are quintiles within this one year, so segments are relative, not absolute.
- Dec 2011 is partial, so it is not compared with full months.
