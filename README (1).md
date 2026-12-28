# InvoiceBridge — Invoice Finance Demo

InvoiceBridge is a university demonstration of an invoice-financing marketplace. It connects businesses with potential funders and demonstrates invoice submission, funding offers, transaction records, platform revenue reporting, and payment-status monitoring.

## Included files
- `app.py` — complete Streamlit application
- `requirements.txt` — Python packages
- `.streamlit/config.toml` — custom visual theme

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Create a new GitHub repository.
2. Upload `app.py`, `requirements.txt`, and the `.streamlit` folder.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Choose **Create app**, select your repository and branch.
5. Set **Main file path** to `app.py`, then deploy.

## Demo workspaces
- **Platform Admin:** overview, revenue & analytics, payment monitoring, invoices/offers, transaction ledger.
- **Business / SME:** submit invoices, view offers, accept/decline offers, see transaction records.
- **Funder:** review eligible invoices, submit funding offers, see funding activity.
- **Buyer:** update a settlement to Pending, Received, or Failed.

## Revenue model shown
1. Transaction/facilitation fee on eligible financing transactions.
2. Optional invoice/business verification service fees.
3. Business subscriptions for reporting and invoice-management tools.

The admin revenue page totals the platform fees stored in the demo transaction ledger. Verification and subscription revenue are displayed as proposed revenue streams until such charges are added to a real business model.

## Important limitation
This is a simulated academic prototype. It does **not** transfer money, verify real invoices, connect to banks or payment gateways, or persist records in a production database. Payment statuses are manually updated for demonstration. A real platform would require legal and regulatory review, appropriate approvals, KYC/AML controls, security, reliable payment integrations, and audited transaction records.
