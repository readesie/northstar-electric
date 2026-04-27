# Power BI for Small Business — Implementation Notes

## Why Power BI (and When to Use It)

Power BI is already in the Microsoft ecosystem that most small businesses use (Microsoft 365, Excel, Outlook). It connects directly to Excel files, CSV exports, and common databases without custom code. For a business owner who doesn't want to learn SQL or Python, Power BI is the right visualization layer.

Experience: Power BI dashboards built and maintained at both Delta Dental of Michigan and Coastal Community Bank. Both in under-resourced IT environments where simplicity and maintainability were requirements, not luxuries.

---

## Cost

- **Power BI Desktop**: Free. For building reports locally.
- **Power BI Pro**: ~$10/user/month. Required for sharing reports with others (e.g., operations manager).
- **Power BI Premium Per User**: ~$20/user/month. For larger organizations.

For Northstar Electric v1: Power BI Desktop (free) is sufficient to build. If sharing is needed, one Power BI Pro license ($10/month) covers it.

---

## Recommended Data Connections for Northstar Electric

| Data Source | Power BI Connector | Notes |
|---|---|---|
| QuickBooks | Native QuickBooks connector or CSV export | QuickBooks Online has a direct connector; Desktop requires CSV export |
| Excel spreadsheets | Native Excel connector | Works immediately, no setup |
| CSV files | Native Text/CSV connector | Works immediately |
| MySQL/MSSQL database | Native database connector | For Phase 2+ when data is in a proper DB |
| Python output files | CSV connector on pipeline output | ETL scripts write CSVs; Power BI reads them |

---

## Dashboard Pages Recommended for v1

1. **Job Performance** — margin by job type, top/bottom 10 jobs by profitability
2. **Customer Health** — contract expiration timeline, account tier breakdown
3. **Crew Utilization** — hours worked vs. available by crew, weekly trend
4. **Financials** — revenue, cost, margin — weekly and monthly view
5. **Vendor/Materials** — top materials spend, price trend over time

---

## Refresh Schedule

For v1, manual refresh is fine. Owner or operations manager refreshes the Power BI file when they want current data. 

For v2 (Phase 3): configure scheduled refresh via Power BI Service (requires Pro license). Set to daily at 5 AM so the Monday morning report is always current.

---

## Alternatives If Power BI Isn't Right

- **Metabase (open source)**: SQL-based, excellent for small business, free self-hosted version. Good if the business moves to a MySQL database.
- **Google Looker Studio (free)**: Works well if business data lives in Google Sheets. No cost.
- **Excel dashboards**: Still valid for Phase 1 if the owner is more comfortable there. Python ETL → Excel pivot tables → email attachment. Gets the job done.

The tooling is secondary to the data. The best dashboard is the one the owner actually reads.
