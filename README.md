# Procurement Approval Delay Analysis — Working Mini Project

## Run in VS Code (Windows)
1. Extract this ZIP.
2. Open the extracted `Procurement_Approval_Analysis` folder in VS Code.
3. Open Terminal > New Terminal.
4. Run:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run app.py
   ```
5. Streamlit opens the working dashboard in your browser.

## Included features
- Built-in sample procurement data (12 requests).
- Upload option for four CSV files.
- Data cleaning: trims text, parses dates, removes duplicate rows.
- Approval path reconstruction for HOD, Finance and Purchase.
- Stage duration, total elapsed days, missing stage and reopened-request analysis.
- Department/category charts, KPI cards and automated interpretation.
- Request-level inspection and searchable full table.
- Processed analysis and approval events stored in SQLite.
- Download analysis as CSV.

## CSV formats for your own data
- `requests.csv`: request_id, department, category, request_date
- `approvals.csv`: request_id, stage, status, timestamp
  - stage values: HOD, Finance, Purchase
  - status values: Approved, Pending, Rejected, Reopened
- `purchase_orders.csv`: po_id, request_id, po_date
- `receipts_invoices.csv`: request_id, receipt_date, invoice_date

Dates should be parseable by Pandas, preferably YYYY-MM-DD.
Keep blank timestamps blank; do not invent missing approval events.

## Assumptions
- Delayed request = more than 10 calendar days from request date to the last recorded invoice, PO, or final approval event.
- Stage durations are calculated from request date to HOD approval, then from HOD to Finance, then Finance to Purchase, using known approved timestamps. If a timestamp is missing, its duration remains blank.
- Reopened status is counted if any event for the request has status `Reopened`.
- This is a learning prototype using illustrative mock data. Adapt stages and business rules to your institution.
