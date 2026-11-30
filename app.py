import streamlit as st
import pandas as pd
import sqlite3, os
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title="Procurement Delay Analysis", page_icon="📊", layout="wide")
st.title("📊 Procurement Approval Delay Analysis")
st.caption("Workflow analytics demo • Sample data is illustrative and can be replaced with your CSV files.")

DATA_DIR="data"
DB_PATH="database/procurement.db"
os.makedirs("database", exist_ok=True)

def demo_data():
    requests = pd.DataFrame([
        ["R001","Computer Science","Computers","2026-11-01"],
        ["R002","Mechanical","Equipment","2026-11-02"],
        ["R003","IT","Software","2026-11-03"],
        ["R004","Civil","Materials","2026-11-04"],
        ["R005","Computer Science","Furniture","2026-11-05"],
        ["R006","Electrical","Lab Equipment","2026-11-06"],
        ["R007","IT","Computers","2026-11-07"],
        ["R008","Mechanical","Materials","2026-11-08"],
        ["R009","Civil","Software","2026-11-09"],
        ["R010","Electrical","Equipment","2026-11-10"],
        ["R011","Computer Science","Software","2026-11-11"],
        ["R012","Mechanical","Computers","2026-11-12"],
    ], columns=["request_id","department","category","request_date"])
    approvals = pd.DataFrame([
        ["R001","HOD","Approved","2026-11-02"],["R001","Finance","Approved","2026-11-05"],["R001","Purchase","Approved","2026-11-07"],
        ["R002","HOD","Approved","2026-11-03"],["R002","Finance","Pending",None],
        ["R003","HOD","Rejected","2026-11-04"],["R003","HOD","Reopened","2026-11-06"],["R003","Finance","Approved","2026-11-10"],["R003","Purchase","Approved","2026-11-12"],
        ["R004","HOD","Approved","2026-11-05"],["R004","Finance","Approved","2026-11-11"],["R004","Purchase","Approved","2026-11-13"],
        ["R005","HOD","Approved","2026-11-06"],["R005","Finance","Approved","2026-11-07"],["R005","Purchase","Pending",None],
        ["R006","HOD","Approved","2026-11-07"],["R006","Finance","Approved","2026-11-09"],["R006","Purchase","Approved","2026-11-14"],
        ["R007","HOD","Approved","2026-11-08"],["R007","Finance","Approved","2026-11-12"],["R007","Purchase","Approved","2026-11-15"],
        ["R008","HOD","Approved","2026-11-09"],["R008","Finance","Approved","2026-11-10"],["R008","Purchase","Approved","2026-11-11"],
        ["R009","HOD","Approved","2026-11-10"],["R009","Finance","Pending",None],
        ["R010","HOD","Approved","2026-11-11"],["R010","Finance","Approved","2026-11-16"],["R010","Purchase","Approved","2026-11-18"],
        ["R011","HOD","Approved","2026-11-12"],["R011","Finance","Approved","2026-11-14"],["R011","Purchase","Approved","2026-11-16"],
        ["R012","HOD","Approved","2026-11-13"],["R012","Finance","Approved","2026-11-18"],["R012","Purchase","Approved","2026-11-20"],
    ], columns=["request_id","stage","status","timestamp"])
    pos=pd.DataFrame([["PO001","R001","2026-11-08"],["PO003","R003","2026-11-13"],["PO004","R004","2026-11-14"],["PO006","R006","2026-11-15"],["PO007","R007","2026-11-16"],["PO008","R008","2026-11-12"],["PO010","R010","2026-11-19"],["PO011","R011","2026-11-17"],["PO012","R012","2026-11-21"]],columns=["po_id","request_id","po_date"])
    rec=pd.DataFrame([["R001","2026-11-12","2026-11-14"],["R003","2026-11-17","2026-11-20"],["R004","2026-11-18","2026-11-20"],["R006","2026-11-20","2026-11-22"],["R007","2026-11-21","2026-11-23"],["R008","2026-11-15","2026-11-18"],["R010","2026-11-23","2026-11-25"],["R011","2026-11-20","2026-11-22"],["R012","2026-11-25","2026-11-27"]],columns=["request_id","receipt_date","invoice_date"])
    return requests,approvals,pos,rec

def clean(df, datecols):
    df=df.copy()
    for c in df.columns:
        if df[c].dtype=="object": df[c]=df[c].astype("string").str.strip()
    for c in datecols:
        if c in df: df[c]=pd.to_datetime(df[c],errors="coerce")
    return df.drop_duplicates()

def analyze(req,app,po,rec):
    req=clean(req,["request_date"])
    app=clean(app,["timestamp"])
    po=clean(po,["po_date"])
    rec=clean(rec,["receipt_date","invoice_date"])
    req["request_id"]=req.request_id.astype(str)
    app["request_id"]=app.request_id.astype(str)
    app["stage"]=app.stage.str.strip().str.title()
    app["status"]=app.status.str.strip().str.title()
    stages=["Hod","Finance","Purchase"]
    rows=[]
    for _,r in req.iterrows():
        rid=str(r.request_id); ev=app[app.request_id==rid].sort_values("timestamp",na_position="last")
        stage_times={}
        for s in stages:
            e=ev[(ev.stage==s)&(ev.status=="Approved")&ev.timestamp.notna()]
            stage_times[s]=e.timestamp.max() if len(e) else pd.NaT
        missing=[s for s in stages if pd.isna(stage_times[s])]
        # Stage duration is calculated between consecutive known approval timestamps.
        durations={}
        prev=pd.to_datetime(r.request_date,errors="coerce")
        for s in stages:
            cur=stage_times[s]
            durations[s]=(cur-prev).total_seconds()/86400 if pd.notna(cur) and pd.notna(prev) else None
            if pd.notna(cur): prev=cur
        reopened=ev.status.eq("Reopened").any()
        po_row=po[po.request_id==rid]
        rec_row=rec[rec.request_id==rid]
        final=app[(app.request_id==rid)&(app.status=="Approved")].timestamp.max()
        end=rec_row.invoice_date.max() if len(rec_row) else (po_row.po_date.max() if len(po_row) else final)
        total=(end-pd.to_datetime(r.request_date)).total_seconds()/86400 if pd.notna(end) and pd.notna(r.request_date) else None
        rows.append({"request_id":rid,"department":r.department,"category":r.category,"request_date":r.request_date,
          "hod_days":durations["Hod"],"finance_days":durations["Finance"],"purchase_days":durations["Purchase"],
          "missing_stages":", ".join(missing) if missing else "None","missing_count":len(missing),
          "reopened":bool(reopened),"total_days":total,"po_date":po_row.po_date.max() if len(po_row) else pd.NaT,
          "receipt_date":rec_row.receipt_date.max() if len(rec_row) else pd.NaT,
          "invoice_date":rec_row.invoice_date.max() if len(rec_row) else pd.NaT})
    summary=pd.DataFrame(rows)
    return req,app,po,rec,summary

st.sidebar.header("Data source")
source=st.sidebar.radio("Choose data",["Use built-in sample data","Upload CSV files"])
if source=="Upload CSV files":
    st.sidebar.info("Upload all four files. Required columns are listed in README.")
    f1=st.sidebar.file_uploader("requests.csv",type="csv")
    f2=st.sidebar.file_uploader("approvals.csv",type="csv")
    f3=st.sidebar.file_uploader("purchase_orders.csv",type="csv")
    f4=st.sidebar.file_uploader("receipts_invoices.csv",type="csv")
    if all([f1,f2,f3,f4]):
        req,app,po,rec=[pd.read_csv(f) for f in [f1,f2,f3,f4]]
    else:
        st.warning("Please upload all four CSV files. Showing sample data until then.")
        req,app,po,rec=demo_data()
else:
    req,app,po,rec=demo_data()

try:
    req,app,po,rec,summary=analyze(req,app,po,rec)
except Exception as e:
    st.error(f"Could not process the uploaded files: {e}")
    st.stop()

# Persist processed data in SQLite
with sqlite3.connect(DB_PATH) as con:
    summary.to_sql("request_analysis",con,if_exists="replace",index=False)
    app.to_sql("approval_events",con,if_exists="replace",index=False)

total=len(summary)
avg=summary.total_days.mean()
delayed=int((summary.total_days>10).sum())
reopened=int(summary.reopened.sum())
missing=int((summary.missing_count>0).sum())
c1,c2,c3,c4,c5=st.columns(5)
c1.metric("Total requests",total)
c2.metric("Avg. end-to-end days",f"{avg:.1f}" if pd.notna(avg) else "N/A")
c3.metric("Delayed > 10 days",delayed)
c4.metric("Reopened requests",reopened)
c5.metric("Missing workflow",missing)

st.subheader("Delay analysis")
left,right=st.columns(2)
stage_avg=pd.DataFrame({"Approval stage":["HOD","Finance","Purchase"],"Average days":[summary.hod_days.mean(),summary.finance_days.mean(),summary.purchase_days.mean()]})
left.plotly_chart(px.bar(stage_avg,x="Approval stage",y="Average days",title="Average duration by approval stage",text_auto=".1f"),use_container_width=True)
dept=summary.groupby("department",as_index=False).total_days.mean().rename(columns={"total_days":"Average total days"})
right.plotly_chart(px.bar(dept,x="department",y="Average total days",title="Average turnaround by department",text_auto=".1f"),use_container_width=True)
left2,right2=st.columns(2)
cat=summary.groupby("category",as_index=False).total_days.mean().rename(columns={"total_days":"Average total days"})
left2.plotly_chart(px.bar(cat,x="category",y="Average total days",title="Average turnaround by category"),use_container_width=True)
status=pd.DataFrame({"Condition":["Complete workflow","Missing stage"],"Requests":[int((summary.missing_count==0).sum()),missing]})
right2.plotly_chart(px.pie(status,names="Condition",values="Requests",title="Workflow completeness"),use_container_width=True)

st.subheader("Automated interpretation")
valid=stage_avg.dropna()
bottleneck=valid.sort_values("Average days",ascending=False).iloc[0] if len(valid) else None
if bottleneck is not None:
    st.write(f"**Main approval bottleneck:** {bottleneck['Approval stage']} stage has the highest average measured duration ({bottleneck['Average days']:.1f} days).")
st.write(f"**Data quality:** {missing} of {total} requests have at least one missing approval stage.")
st.write(f"**Rework:** {reopened} requests were reopened.")
st.caption("Delay threshold is set to more than 10 calendar days for this demonstration. Stage durations use consecutive known approval timestamps; missing timestamps are not invented.")

st.subheader("Inspect individual request")
selected=st.selectbox("Select request ID",summary.request_id.tolist())
detail=summary[summary.request_id==selected].iloc[0]
a,b,c=st.columns(3)
a.metric("Total elapsed days",f"{detail.total_days:.1f}" if pd.notna(detail.total_days) else "Unknown")
b.metric("Missing stages",int(detail.missing_count))
c.metric("Reopened","Yes" if detail.reopened else "No")
st.write("**Reconstructed path**")
path=["Request created"]
for s,col in [("HOD","hod_days"),("Finance","finance_days"),("Purchase","purchase_days")]:
    if s.lower() in detail.missing_stages.lower(): path.append(f"{s}: Missing / not approved")
    else: path.append(f"{s}: Approved")
path += ["Purchase order: Recorded" if pd.notna(detail.po_date) else "Purchase order: Missing",
         "Receipt: Recorded" if pd.notna(detail.receipt_date) else "Receipt: Missing",
         "Invoice: Recorded" if pd.notna(detail.invoice_date) else "Invoice: Missing"]
st.info("  →  ".join(path))
st.write("**Approval event history**")
events=app[app.request_id==selected].sort_values("timestamp",na_position="last")
st.dataframe(events,use_container_width=True)
st.write("**Analysis record**")
st.dataframe(summary[summary.request_id==selected],use_container_width=True)

st.subheader("All request records")
search=st.text_input("Search by request ID, department or category")
view=summary.copy()
if search:
    mask=view.astype(str).apply(lambda col: col.str.contains(search,case=False,na=False)).any(axis=1)
    view=view[mask]
st.dataframe(view,use_container_width=True)
csv=summary.to_csv(index=False).encode("utf-8")
st.download_button("Download analysis CSV",csv,"procurement_analysis.csv","text/csv")
st.caption("SQLite database is saved at database/procurement.db. Sample records are mock data, not real institutional procurement records.")
