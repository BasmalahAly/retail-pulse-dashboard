# Retail Pulse — Sales Intelligence Dashboard

A Streamlit BI app built on the UCI Online Retail dataset. Explore sales trends, top products, market performance, order relationships, and buying patterns with interactive filters and downloadable data.

## Highlights

- Six sidebar filters: invoice date, market, product name, customer type, weekday, and order hour, with safe empty-state handling.
- Five KPI cards: net sales, orders, customers, average order value, and units sold. The first four compare against the previous period of equal length.
- Five interactive Plotly views: monthly sales trend, top markets, best-selling products, orders-versus-sales relationship, and weekday/hour heatmap.
- Filter-aware insight callout and one-click CSV download of every matching transaction.
- Warm cream, terracotta, plum, and sage visual theme.
- Clean, cached data loading through a path relative to `app.py`.

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

The cleaned dataset is included at `data/online_retail_clean.csv`, so no download is needed to launch the app.

## Data and cleaning

Source: [UCI Machine Learning Repository — Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail), Daqing Chen (2015), DOI: [10.24432/C5BW33](https://doi.org/10.24432/C5BW33). The source covers purchases from 1 December 2010 to 9 December 2011. UCI licenses the dataset under CC BY 4.0; retain this attribution when redistributing.

The shipped CSV has 397,884 purchase lines. It excludes cancellation invoices, non-positive quantities or prices, and rows with missing customer, description, or invoice date. `Revenue` is `Quantity × UnitPrice` (GBP). The original source CSV is included in `data/source/`; `scripts/clean_dataset.py` reproduces the cleaned file.

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository and push this project.
2. Open [share.streamlit.io](https://share.streamlit.io), connect GitHub, and select `app.py` as the app entry point.
3. Choose the default branch and deploy. No secrets are required.

Keep the included data file in the repository for the app to run immediately after deployment. For large-file limits, use Git LFS or host the dataset separately and update the loader path.

## Suggested conventional commit sequence

- `feat: add cleaned UCI retail transaction data`
- `feat: build interactive Streamlit sales dashboard`
- `docs: add setup and deployment guide`

## Project structure

```text
app.py
requirements.txt
.streamlit/config.toml
data/online_retail_clean.csv
data/source/online_retail.csv
scripts/clean_dataset.py
README.md
```



## Live app

[Open Retail Pulse](https://retail-pulse-dashboard-c4eacpxm8urckqd3n4emdp.streamlit.app/)
