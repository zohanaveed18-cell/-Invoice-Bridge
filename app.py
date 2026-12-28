import streamlit as st
import pandas as pd
from datetime import date, datetime, timedelta
from decimal import Decimal

st.set_page_config(page_title="InvoiceBridge | Invoice Finance", page_icon="◈", layout="wide")

# ---------- Brand styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:#f5f6fa;color:#20243a;}
[data-testid="stSidebar"] {background:#20243a;}
[data-testid="stSidebar"] * {color:#f7f7fb !important;}
.brand {font-family:'Manrope',sans-serif;font-size:27px;font-weight:800;color:#fff;letter-spacing:-1px;}
.brand span {color:#e8b86d;}
.tagline {font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#b7bdd0;margin-top:-7px;}
.hero {background:linear-gradient(115deg,#292d49,#414568);padding:27px 30px;border-radius:18px;color:white;margin-bottom:20px;}
.hero h1 {font-family:'Manrope',sans-serif;font-size:29px;margin:0 0 7px 0;color:white;}
.hero p {color:#d9dced;margin:0;font-size:14px;}
.metric-card {background:white;border:1px solid #e7e9f0;border-radius:15px;padding:17px 18px;min-height:112px;box-shadow:0 3px 12px rgba(31,39,70,.035);}
.metric-label {font-size:12px;color:#747b91;font-weight:600;text-transform:uppercase;letter-spacing:.7px;}
.metric-value {font-family:'Manrope',sans-serif;font-size:25px;font-weight:800;color:#252a45;margin-top:7px;}
.metric-note {font-size:11px;color:#9298a9;margin-top:3px;}
.section {font-family:'Manrope',sans-serif;font-weight:800;color:#282d49;font-size:18px;margin:22px 0 10px;}
.panel {background:white;border:1px solid #e7e9f0;border-radius:15px;padding:18px 20px;margin-bottom:12px;}
.pill {display:inline-block;border-radius:20px;padding:4px 10px;font-size:11px;font-weight:700;background:#edf5f2;color:#28745f;}
div.stButton > button {border-radius:9px;font-weight:700;border:0;}
.stButton>button[kind="primary"] {background:#bd8950;color:white;}
div[data-testid="stMetric"] {background:white;border:1px solid #e7e9f0;padding:14px;border-radius:12px;}
[data-testid="stDataFrame"] {border:1px solid #e7e9f0;border-radius:12px;overflow:hidden;}
.small-muted {color:#7d8499;font-size:12px;}
</style>
""", unsafe_allow_html=True)

# ---------- Demo data ----------
def seed_data():
    if "invoices" not in st.session_state:
        st.session_state.invoices = [
            {"Invoice ID":"IB-2401","Business":"Northstar Supplies","Buyer":"Crescent Retail Ltd.","Amount (PKR)":500000,"Due Date":date.today()+timedelta(days=38),"Status":"Verified","Risk":"Low","Submitted":date.today()-timedelta(days=3)},
            {"Invoice ID":"IB-2402","Business":"Urban Pack Co.","Buyer":"Metro Foods","Amount (PKR)":320000,"Due Date":date.today()+timedelta(days=52),"Status":"Under Review","Risk":"Medium","Submitted":date.today()-timedelta(days=2)},
            {"Invoice ID":"IB-2403","Business":"Apex Components","Buyer":"Prime Manufacturing","Amount (PKR)":275000,"Due Date":date.today()+timedelta(days=24),"Status":"Funded","Risk":"Low","Submitted":date.today()-timedelta(days=7)},
            {"Invoice ID":"IB-2404","Business":"Greenline Traders","Buyer":"City Wholesale","Amount (PKR)":410000,"Due Date":date.today()+timedelta(days=61),"Status":"Verified","Risk":"Medium","Submitted":date.today()-timedelta(days=1)}
        ]
    if "offers" not in st.session_state:
        st.session_state.offers = [
            {"Offer ID":"OFF-501","Invoice ID":"IB-2401","Funder":"Summit Capital","Funding Amount (PKR)":480000,"Platform Fee (PKR)":4800,"Term (days)":38,"Status":"Awaiting business"},
            {"Offer ID":"OFF-502","Invoice ID":"IB-2403","Funder":"Cedar Finance","Funding Amount (PKR)":264000,"Platform Fee (PKR)":2640,"Term (days)":24,"Status":"Accepted"}
        ]
    if "transactions" not in st.session_state:
        st.session_state.transactions = [
            {"Transaction ID":"TXN-9001","Invoice ID":"IB-2403","Business":"Apex Components","Funder":"Cedar Finance","Invoice Value (PKR)":275000,"Funding Paid (PKR)":264000,"Platform Fee (PKR)":2640,"Buyer Payment (PKR)":275000,"Payment Status":"Received","Funding Status":"Paid to business","Created":date.today()-timedelta(days=5),"Received Date":date.today()-timedelta(days=1)},
            {"Transaction ID":"TXN-9002","Invoice ID":"IB-2398","Business":"BluePeak Services","Funder":"Summit Capital","Invoice Value (PKR)":180000,"Funding Paid (PKR)":172000,"Platform Fee (PKR)":1720,"Buyer Payment (PKR)":180000,"Payment Status":"Pending","Funding Status":"Paid to business","Created":date.today()-timedelta(days=2),"Received Date":None}
        ]
    if "role" not in st.session_state:
        st.session_state.role = "Platform Admin"

seed_data()

def money(x):
    return f"Rs. {float(x):,.0f}"

def metric_card(label, value, note=""):
    st.markdown(f"""<div class="metric-card"><div class="metric-label">{label}</div>
    <div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>""", unsafe_allow_html=True)

def header(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def fee_total():
    return sum(float(t.get("Platform Fee (PKR)",0)) for t in st.session_state.transactions)

def received_total():
    return sum(float(t.get("Buyer Payment (PKR)",0)) for t in st.session_state.transactions if t.get("Payment Status")=="Received")

def status_counts():
    tx = st.session_state.transactions
    return {
        "Received":sum(1 for t in tx if t["Payment Status"]=="Received"),
        "Pending":sum(1 for t in tx if t["Payment Status"]=="Pending"),
        "Failed":sum(1 for t in tx if t["Payment Status"]=="Failed")
    }

# ---------- Navigation ----------
with st.sidebar:
    st.markdown('<div class="brand">invoice<span>bridge</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="tagline">INVOICE FINANCE PLATFORM</div>', unsafe_allow_html=True)
    st.divider()
    role = st.selectbox("View workspace", ["Platform Admin","Business / SME","Funder","Buyer"], key="role")
    pages = {
        "Platform Admin":["Overview","Revenue & Analytics","Payment Monitoring","All Invoices & Offers","Transaction Ledger"],
        "Business / SME":["Overview","Submit Invoice","My Invoices & Offers","Transaction Ledger"],
        "Funder":["Overview","Funding Marketplace","My Funding Activity","Transaction Ledger"],
        "Buyer":["Overview","Buyer Payments","Transaction Ledger"]
    }
    page = st.radio("Workspace menu",pages[role])
    st.divider()
    st.caption("Academic prototype • Sample records")
    st.caption("No real payments are processed.")

# ---------- Pages ----------
if page == "Overview":
    header("Good business starts with better cash flow.", "A single workspace for invoice submission, funding offers and settlement visibility.")
    invoices = st.session_state.invoices
    tx = st.session_state.transactions
    c1,c2,c3,c4 = st.columns(4)
    with c1: metric_card("Invoices in system",len(invoices),"All submitted records")
    with c2: metric_card("Invoice value",money(sum(i["Amount (PKR)"] for i in invoices)),"Total submitted value")
    with c3: metric_card("Platform fee revenue",money(fee_total()),"Illustrative earned fees")
    with c4: metric_card("Buyer payments received",money(received_total()),"Received status only")
    st.markdown('<div class="section">Platform activity</div>',unsafe_allow_html=True)
    a,b = st.columns([1.2,1])
    with a:
        st.markdown('<div class="panel"><b>Invoice journey</b><p class="small-muted">How a financing request moves through the platform.</p>① Submit invoice　 →　② Review details　 →　③ Funder offer　 →　④ Funding　 →　⑤ Buyer settlement</div>',unsafe_allow_html=True)
    with b:
        counts=status_counts()
        st.markdown('<div class="panel"><b>Payment status snapshot</b>',unsafe_allow_html=True)
        for k,v in counts.items():
            st.write(f"**{k}:** {v}")
        st.markdown('</div>',unsafe_allow_html=True)
    st.markdown('<div class="section">Latest transactions</div>',unsafe_allow_html=True)
    if tx: st.dataframe(pd.DataFrame(tx).tail(5),use_container_width=True,hide_index=True)

elif page == "Revenue & Analytics":
    header("Revenue & analytics","Monitor how the platform earns revenue and review the value moving through recorded demo transactions.")
    tx=st.session_state.transactions
    fees=fee_total()
    received=received_total()
    pending=sum(float(t["Buyer Payment (PKR)"]) for t in tx if t["Payment Status"]=="Pending")
    c1,c2,c3,c4=st.columns(4)
    with c1: metric_card("Total platform fees",money(fees),"Revenue recorded in demo")
    with c2: metric_card("Received payments",money(received),"Buyer payments marked received")
    with c3: metric_card("Pending payments",money(pending),"Awaiting payment confirmation")
    with c4: metric_card("Transactions",len(tx),"All recorded transactions")
    st.markdown('<div class="section">Revenue streams</div>',unsafe_allow_html=True)
    rev=pd.DataFrame([
        {"Revenue source":"Transaction / facilitation fee","How it works":"A disclosed fee on completed eligible financing","Recorded amount (PKR)":fees},
        {"Revenue source":"Verification service fee","How it works":"Optional business or invoice review service","Recorded amount (PKR)":0},
        {"Revenue source":"Business subscription","How it works":"Monthly access to reporting and management tools","Recorded amount (PKR)":0}
    ])
    st.dataframe(rev,use_container_width=True,hide_index=True)
    st.caption("Only the transaction/facilitation fees in the sample ledger are included in the current revenue total. Other revenue streams are shown as proposed models.")
    st.markdown('<div class="section">Fee income by transaction</div>',unsafe_allow_html=True)
    if tx:
        df=pd.DataFrame(tx)[["Transaction ID","Invoice ID","Platform Fee (PKR)","Payment Status","Created"]]
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button("Download revenue report (CSV)",df.to_csv(index=False).encode("utf-8"),"invoicebridge_revenue_report.csv","text/csv")

elif page == "Payment Monitoring":
    header("Payment monitoring","Track whether buyer payments have been received, are still pending, or have failed.")
    tx=st.session_state.transactions
    counts=status_counts()
    a,b,c=st.columns(3)
    with a: metric_card("Received",counts["Received"],"Payment marked as received")
    with b: metric_card("Pending",counts["Pending"],"Awaiting buyer settlement")
    with c: metric_card("Failed",counts["Failed"],"Requires follow-up")
    st.markdown('<div class="section">Update a payment record</div>',unsafe_allow_html=True)
    if tx:
        options=[f'{t["Transaction ID"]} · {t["Invoice ID"]}' for t in tx]
        chosen=st.selectbox("Select transaction",options)
        idx=options.index(chosen)
        current=tx[idx]["Payment Status"]
        new_status=st.selectbox("Payment status",["Pending","Received","Failed"],index=["Pending","Received","Failed"].index(current))
        if st.button("Save payment status",type="primary"):
            tx[idx]["Payment Status"]=new_status
            tx[idx]["Received Date"]=date.today() if new_status=="Received" else None
            st.success(f'{tx[idx]["Transaction ID"]} updated to {new_status}.')
            st.rerun()
    st.markdown('<div class="section">Payment register</div>',unsafe_allow_html=True)
    if tx: st.dataframe(pd.DataFrame(tx)[["Transaction ID","Invoice ID","Business","Buyer Payment (PKR)","Payment Status","Received Date"] if "Received Date" in pd.DataFrame(tx).columns else ["Transaction ID","Invoice ID","Business","Buyer Payment (PKR)","Payment Status"]],use_container_width=True,hide_index=True)

elif page == "Submit Invoice":
    header("Submit an invoice","Add an unpaid invoice to the demonstration marketplace.")
    with st.form("submit_invoice",clear_on_submit=True):
        a,b=st.columns(2)
        with a:
            business=st.text_input("Business name")
            buyer=st.text_input("Buyer / customer")
            amount=st.number_input("Invoice amount (PKR)",min_value=1000,step=5000,value=100000)
        with b:
            due=st.date_input("Invoice due date",value=date.today()+timedelta(days=60))
            risk=st.selectbox("Initial risk category",["Low","Medium","High"])
            invoice_file=st.file_uploader("Attach invoice (optional)",type=["pdf","png","jpg","jpeg"])
        ok=st.form_submit_button("Add invoice",type="primary")
    if ok:
        if not business.strip() or not buyer.strip(): st.error("Please enter both the business and buyer names.")
        else:
            new_id=f"IB-{2400+len(st.session_state.invoices)+1}"
            st.session_state.invoices.append({"Invoice ID":new_id,"Business":business.strip(),"Buyer":buyer.strip(),"Amount (PKR)":int(amount),"Due Date":due,"Status":"Under Review","Risk":risk,"Submitted":date.today()})
            st.success(f"Invoice {new_id} added to the demo.")
            st.rerun()

elif page == "My Invoices & Offers" or page == "All Invoices & Offers":
    header("Invoice workspace","Review submitted invoices and the funding offers attached to them.")
    inv=st.session_state.invoices
    st.dataframe(pd.DataFrame(inv),use_container_width=True,hide_index=True)
    st.markdown('<div class="section">Funding offers</div>',unsafe_allow_html=True)
    offers=st.session_state.offers
    if offers:
        st.dataframe(pd.DataFrame(offers),use_container_width=True,hide_index=True)
        pending=[o for o in offers if o["Status"]=="Awaiting business"]
        if role=="Business / SME" and pending:
            choice=st.selectbox("Choose an offer to respond to",[o["Offer ID"] for o in pending])
            response=st.radio("Your decision",["Accept","Decline"],horizontal=True)
            if st.button("Submit decision",type="primary"):
                offer=next(o for o in offers if o["Offer ID"]==choice)
                offer["Status"]="Accepted" if response=="Accept" else "Declined"
                if response=="Accept":
                    invoice=next((i for i in inv if i["Invoice ID"]==offer["Invoice ID"]),None)
                    if invoice: invoice["Status"]="Funded"
                    if not any(t["Invoice ID"]==offer["Invoice ID"] for t in st.session_state.transactions):
                        st.session_state.transactions.append({"Transaction ID":f'TXN-{9001+len(st.session_state.transactions)}',"Invoice ID":offer["Invoice ID"],"Business":invoice["Business"] if invoice else "Demo business","Funder":offer["Funder"],"Invoice Value (PKR)":invoice["Amount (PKR)"] if invoice else offer["Funding Amount (PKR)"],"Funding Paid (PKR)":offer["Funding Amount (PKR)"],"Platform Fee (PKR)":offer["Platform Fee (PKR)"],"Buyer Payment (PKR)":invoice["Amount (PKR)"] if invoice else offer["Funding Amount (PKR)"],"Payment Status":"Pending","Funding Status":"Paid to business","Created":date.today(),"Received Date":None})
                st.success("Your decision has been recorded in the demo.")
                st.rerun()
    else: st.info("No offers have been created yet.")

elif page == "Funding Marketplace":
    header("Funding marketplace","Funders can review eligible invoice requests and create an illustrative funding offer.")
    eligible=[i for i in st.session_state.invoices if i["Status"] in ["Verified","Under Review"]]
    if eligible:
        chosen=st.selectbox("Select an invoice", [i["Invoice ID"] for i in eligible])
        invoice=next(i for i in eligible if i["Invoice ID"]==chosen)
        st.markdown(f'<div class="panel"><b>{invoice["Business"]}</b><br>Buyer: {invoice["Buyer"]}<br>Invoice value: {money(invoice["Amount (PKR)"])}<br>Due date: {invoice["Due Date"]}<br>Risk category: {invoice["Risk"]}</div>',unsafe_allow_html=True)
        with st.form("fund_offer"):
            funder=st.text_input("Funder / institution name",value="Summit Capital")
            funding=st.number_input("Proposed funding amount (PKR)",min_value=1000,max_value=int(invoice["Amount (PKR)"]),value=max(1000,int(invoice["Amount (PKR)"]*.96)),step=1000)
            fee=st.number_input("Platform facilitation fee (PKR)",min_value=0,value=int(funding*.01),step=100)
            term=st.number_input("Repayment term (days)",min_value=1,value=max(1,(invoice["Due Date"]-date.today()).days))
            submit=st.form_submit_button("Send funding offer",type="primary")
        if submit:
            oid=f"OFF-{501+len(st.session_state.offers)}"
            st.session_state.offers.append({"Offer ID":oid,"Invoice ID":chosen,"Funder":funder,"Funding Amount (PKR)":int(funding),"Platform Fee (PKR)":int(fee),"Term (days)":int(term),"Status":"Awaiting business"})
            st.success(f"Offer {oid} sent to the business.")
            st.rerun()
    else: st.info("No invoices are currently available for offers.")

elif page == "My Funding Activity":
    header("My funding activity","View the offers submitted by the funder workspace.")
    mine=pd.DataFrame(st.session_state.offers)
    if not mine.empty: st.dataframe(mine,use_container_width=True,hide_index=True)
    else: st.info("No funding offers yet.")

elif page == "Buyer Payments":
    header("Buyer settlement desk","Update the payment status after the buyer settles an invoice.")
    tx=st.session_state.transactions
    if tx:
        options=[f'{t["Transaction ID"]} · {t["Invoice ID"]}' for t in tx]
        selected=st.selectbox("Transaction to update",options)
        idx=options.index(selected)
        st.write("Business:",tx[idx]["Business"])
        st.write("Amount due:",money(tx[idx]["Buyer Payment (PKR)"]))
        status=st.selectbox("Settlement status",["Pending","Received","Failed"],index=["Pending","Received","Failed"].index(tx[idx]["Payment Status"]))
        if st.button("Update settlement",type="primary"):
            tx[idx]["Payment Status"]=status
            tx[idx]["Received Date"]=date.today() if status=="Received" else None
            st.success("Settlement status updated in the demo ledger.")
            st.rerun()
    else: st.info("There are no transactions to display.")

elif page == "Transaction Ledger":
    header("Transaction ledger","A consolidated record of funding and buyer settlement activity.")
    tx=pd.DataFrame(st.session_state.transactions)
    if not tx.empty:
        st.dataframe(tx,use_container_width=True,hide_index=True)
        st.download_button("Export transaction ledger (CSV)",tx.to_csv(index=False).encode("utf-8"),"invoicebridge_transactions.csv","text/csv")
    else: st.info("No transactions have been recorded.")

st.divider()
st.caption("InvoiceBridge · Educational invoice-financing prototype · All transactions and payment updates are simulated. No bank, wallet or payment gateway is connected.")
