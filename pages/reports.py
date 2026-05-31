import streamlit as st
import pandas as pd
import io

st.title("Reports")

ses_df = pd.read_excel("data/ses_entries.xlsx")
liability_df = pd.read_excel("data/liability_entries.xlsx")
payment_df = pd.read_excel("data/payment_entries.xlsx")

# -----------------------------
# Outstanding Invoice Report
# -----------------------------

st.subheader("Outstanding Invoice Report")

report_df = liability_df.copy()

payment_summary = (
    payment_df.groupby("BP_ID")["Payment Amount"]
    .sum()
    .reset_index()
)

payment_summary.columns = [
    "BP_ID",
    "Paid Amount"
]

report_df = report_df.merge(
    payment_summary,
    on="BP_ID",
    how="left"
)

report_df["Paid Amount"] = (
    report_df["Paid Amount"]
    .fillna(0)
)

report_df["Outstanding"] = (
    report_df["Net Payable"]
    - report_df["Paid Amount"]
)

report_df = report_df.merge(
    ses_df[
        [
            "BP_ID",
            "Company",
            "Vendor Name",
            "PO Number"
        ]
    ],
    on="BP_ID",
    how="left"
)

outstanding_report = report_df[
    [
        "BP_ID",
        "Company",
        "Vendor Name",
        "PO Number",
        "Invoice Number",
        "Net Payable",
        "Paid Amount",
        "Outstanding"
    ]
]

st.dataframe(
    outstanding_report,
    use_container_width=True
)

excel_buffer = io.BytesIO()

with pd.ExcelWriter(
    excel_buffer,
    engine="openpyxl"
) as writer:

    outstanding_report.to_excel(
        writer,
        index=False,
        sheet_name="Outstanding"
    )

st.download_button(
    "Download Outstanding Report",
    data=excel_buffer.getvalue(),
    file_name="Outstanding_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
st.subheader("Vendor Wise Report")

vendor_report = (
    outstanding_report
    .groupby("Vendor Name")
    [
        [
            "Net Payable",
            "Paid Amount",
            "Outstanding"
        ]
    ]
    .sum()
    .reset_index()
)

st.dataframe(
    vendor_report,
    use_container_width=True
)

excel_buffer = io.BytesIO()

with pd.ExcelWriter(
    excel_buffer,
    engine="openpyxl"
) as writer:

    vendor_report.to_excel(
        writer,
        index=False,
        sheet_name="Vendor Wise"
    )

st.download_button(
    "Download Vendor Report",
    data=excel_buffer.getvalue(),
    file_name="Vendor_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
st.subheader("Company Wise Report")

company_report = (
    outstanding_report
    .groupby("Company")
    [
        [
            "Net Payable",
            "Paid Amount",
            "Outstanding"
        ]
    ]
    .sum()
    .reset_index()
)

st.dataframe(
    company_report,
    use_container_width=True
)

excel_buffer = io.BytesIO()

with pd.ExcelWriter(
    excel_buffer,
    engine="openpyxl"
) as writer:

    company_report.to_excel(
        writer,
        index=False,
        sheet_name="Company Wise"
    )

st.download_button(
    "Download Company Report",
    data=excel_buffer.getvalue(),
    file_name="Company_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
st.subheader("MSME Report")

msme_report = report_df[
    report_df["MSME"]
    .astype(str)
    .str.upper()
    == "YES"
]

st.dataframe(
    msme_report,
    use_container_width=True
)

excel_buffer = io.BytesIO()

with pd.ExcelWriter(
    excel_buffer,
    engine="openpyxl"
) as writer:

    msme_report.to_excel(
        writer,
        index=False,
        sheet_name="MSME"
    )

st.download_button(
    "Download MSME Report",
    data=excel_buffer.getvalue(),
    file_name="MSME_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
st.subheader("PO Wise Report")

po_report = (
    outstanding_report
    .groupby("PO Number")
    [
        [
            "Net Payable",
            "Paid Amount",
            "Outstanding"
        ]
    ]
    .sum()
    .reset_index()
)

st.dataframe(
    po_report,
    use_container_width=True
)

excel_buffer = io.BytesIO()

with pd.ExcelWriter(
    excel_buffer,
    engine="openpyxl"
) as writer:

    po_report.to_excel(
        writer,
        index=False,
        sheet_name="PO Wise"
    )

st.download_button(
    "Download PO Report",
    data=excel_buffer.getvalue(),
    file_name="PO_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
