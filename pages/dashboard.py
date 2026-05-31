import streamlit as st
import pandas as pd

st.title("Dashboard")

# -------------------------
# Load Data
# -------------------------

ses_df = pd.read_excel("data/ses_entries.xlsx")
liability_df = pd.read_excel("data/liability_entries.xlsx")
payment_df = pd.read_excel("data/payment_entries.xlsx")
bank_df = pd.read_excel("data/bank_remittance.xlsx")

# -------------------------
# Calculations
# -------------------------

total_liability = liability_df["Net Payable"].sum()

total_paid = payment_df["Payment Amount"].sum()

outstanding = total_liability - total_paid

invoice_count = len(liability_df)

vendor_count = ses_df["Vendor Name"].nunique()

company_count = ses_df["Company"].nunique()

msme_outstanding = 0

for _, row in liability_df.iterrows():

    bp_id = row["BP_ID"]

    paid = payment_df[
        payment_df["BP_ID"] == bp_id
    ]["Payment Amount"].sum()

    balance = row["Net Payable"] - paid

    if str(row["MSME"]).upper() == "YES":

        msme_outstanding += balance

pending_clearing = len(
    bank_df[
        bank_df["Bank Cleared Date"].isna()
    ]
)

# -------------------------
# KPI Cards
# -------------------------

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Liability",
        f"{total_liability:,.0f}"
    )

with col2:
    st.metric(
        "Total Paid",
        f"{total_paid:,.0f}"
    )

with col3:
    st.metric(
        "Outstanding",
        f"{outstanding:,.0f}"
    )

with col4:
    st.metric(
        "MSME Outstanding",
        f"{msme_outstanding:,.0f}"
    )

col5, col6, col7, col8 = st.columns(4)

with col5:
    st.metric(
        "Invoices",
        invoice_count
    )

with col6:
    st.metric(
        "Vendors",
        vendor_count
    )

with col7:
    st.metric(
        "Companies",
        company_count
    )

with col8:
    st.metric(
        "Pending Clearing",
        pending_clearing
    )

# -------------------------
# Company Wise Outstanding
# -------------------------

st.subheader("Company Wise Outstanding")

payment_summary = (
    payment_df.groupby("BP_ID")
    ["Payment Amount"]
    .sum()
    .reset_index()
)

payment_summary.columns = [
    "BP_ID",
    "Paid Amount"
]

company_df = liability_df.merge(
    payment_summary,
    on="BP_ID",
    how="left"
)

company_df["Paid Amount"] = (
    company_df["Paid Amount"]
    .fillna(0)
)

company_df["Outstanding"] = (
    company_df["Net Payable"]
    - company_df["Paid Amount"]
)

company_df = company_df.merge(
    ses_df[
        ["BP_ID", "Company"]
    ],
    on="BP_ID",
    how="left"
)

company_chart = (
    company_df.groupby("Company")
    ["Outstanding"]
    .sum()
)

st.bar_chart(company_chart)

# -------------------------
# Vendor Wise Outstanding
# -------------------------

st.subheader("Top Vendors Outstanding")

vendor_df = company_df.merge(
    ses_df[
        ["BP_ID", "Vendor Name"]
    ],
    on="BP_ID",
    how="left"
)

vendor_chart = (
    vendor_df.groupby("Vendor Name")
    ["Outstanding"]
    .sum()
    .sort_values(
        ascending=False
    )
    .head(10)
)

st.bar_chart(vendor_chart)

# -------------------------
# Recent Invoices
# -------------------------

st.subheader("Recent Liability Entries")

st.dataframe(
    liability_df.tail(10),
    use_container_width=True
)