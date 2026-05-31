import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.title("Liability Entry")

LIABILITY_FILE = "data/liability_entries.xlsx"
SES_FILE = "data/ses_entries.xlsx"
VENDOR_FILE = "data/vendor_master.xlsx"
AUDIT_FILE = "data/audit_log.xlsx"

# -----------------------------
# Create file if not exists
# -----------------------------

if not os.path.exists(LIABILITY_FILE):

    pd.DataFrame(columns=[
        "BP_ID",
        "Liability Date",
        "Liability Doc No",
        "Invoice Number",
        "Invoice Date",
        "Taxable Amount",
        "GST",
        "TDS",
        "Advance",
        "Other Deductions",
        "Net Payable",
        "MSME"
    ]).to_excel(LIABILITY_FILE, index=False)

# -----------------------------
# Load Data
# -----------------------------

ses_df = pd.read_excel(SES_FILE)
liability_df = pd.read_excel(LIABILITY_FILE)
vendor_df = pd.read_excel(VENDOR_FILE)

# -----------------------------
# BP IDs available
# Only those without invoice
# -----------------------------

used_bp = liability_df["BP_ID"].astype(str).tolist()

available_bp = [
    bp for bp in ses_df["BP_ID"].astype(str).tolist()
    if bp not in used_bp
]

st.subheader("Create Liability Entry")

if len(available_bp) == 0:

    st.warning("No BP IDs available for Liability Entry")

else:

    bp_id = st.selectbox(
        "BP ID",
        available_bp
    )

    ses_row = ses_df[
        ses_df["BP_ID"] == bp_id
    ].iloc[0]

    vendor_name = ses_row["Vendor Name"]

    vendor_row = vendor_df[
        vendor_df["Vendor Name"] == vendor_name
    ].iloc[0]

    msme = vendor_row["MSME"]

    st.info(f"Vendor : {vendor_name}")
    st.info(f"MSME : {msme}")

    liability_date = st.date_input(
        "Liability Date"
    )

    liability_doc = st.text_input(
        "Liability Document Number"
    )

    invoice_no = st.text_input(
        "Invoice Number"
    )

    invoice_date = st.date_input(
        "Invoice Date"
    )

    taxable = st.number_input(
        "Taxable Amount",
        min_value=0.0
    )

    gst = st.number_input(
        "GST",
        min_value=0.0
    )

    tds = st.number_input(
        "TDS",
        min_value=0.0
    )

    advance = st.number_input(
        "Advance",
        min_value=0.0
    )

    other_deduction = st.number_input(
        "Other Deductions",
        min_value=0.0
    )

    net_payable = (
        taxable +
        gst -
        tds -
        advance -
        other_deduction
    )

    st.success(
        f"Net Payable : {net_payable:,.2f}"
    )

    if st.button(
        "Save Liability",
        key="save_liability"
    ):

        new_row = pd.DataFrame([{
            "BP_ID": bp_id,
            "Liability Date": liability_date,
            "Liability Doc No": liability_doc,
            "Invoice Number": invoice_no,
            "Invoice Date": invoice_date,
            "Taxable Amount": taxable,
            "GST": gst,
            "TDS": tds,
            "Advance": advance,
            "Other Deductions": other_deduction,
            "Net Payable": net_payable,
            "MSME": msme
        }])

        liability_df = pd.concat(
            [liability_df, new_row],
            ignore_index=True
        )

        liability_df.to_excel(
            LIABILITY_FILE,
            index=False
        )

        if os.path.exists(AUDIT_FILE):

            audit_df = pd.read_excel(
                AUDIT_FILE
            )

            audit_row = pd.DataFrame([{
                "DateTime": datetime.now(),
                "User": st.session_state.get(
                    "username",
                    "Unknown"
                ),
                "Action": "CREATE",
                "Module": "LIABILITY",
                "BP_ID": bp_id,
                "Details": str(
                    new_row.iloc[0].to_dict()
                )
            }])

            audit_df = pd.concat(
                [audit_df, audit_row],
                ignore_index=True
            )

            audit_df.to_excel(
                AUDIT_FILE,
                index=False
            )

        st.success(
            "Liability Saved Successfully"
        )

        st.rerun()

# -----------------------------
# Existing Liability Entries
# -----------------------------


st.subheader("Existing Liability Entries")

for index, row in liability_df.iterrows():

    with st.expander(
        f"{row['BP_ID']} | {row['Invoice Number']}"
    ):

        liability_date_edit = st.date_input(
            "Liability Date",
            value=pd.to_datetime(
                row["Liability Date"]
            ),
            key=f"liab_date_{index}"
        )

        liability_doc_edit = st.text_input(
            "Liability Doc No",
            value=str(row["Liability Doc No"]),
            key=f"liab_doc_{index}"
        )

        invoice_no_edit = st.text_input(
            "Invoice Number",
            value=str(row["Invoice Number"]),
            key=f"inv_no_{index}"
        )

        invoice_date_edit = st.date_input(
            "Invoice Date",
            value=pd.to_datetime(
                row["Invoice Date"]
            ),
            key=f"inv_date_{index}"
        )

        taxable_edit = st.number_input(
            "Taxable Amount",
            min_value=0.0,
            value=float(row["Taxable Amount"]),
            key=f"tax_{index}"
        )

        gst_edit = st.number_input(
            "GST",
            min_value=0.0,
            value=float(row["GST"]),
            key=f"gst_{index}"
        )

        tds_edit = st.number_input(
            "TDS",
            min_value=0.0,
            value=float(row["TDS"]),
            key=f"tds_{index}"
        )

        advance_edit = st.number_input(
            "Advance",
            min_value=0.0,
            value=float(row["Advance"]),
            key=f"adv_{index}"
        )

        other_edit = st.number_input(
            "Other Deductions",
            min_value=0.0,
            value=float(row["Other Deductions"]),
            key=f"other_{index}"
        )

        new_net_payable = (
            taxable_edit +
            gst_edit -
            tds_edit -
            advance_edit -
            other_edit
        )

        st.info(
            f"Net Payable : {new_net_payable:,.2f}"
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "Update",
                key=f"update_liability_{index}"
            ):

                old_row = row.to_dict()

                liability_df.loc[
                    index,
                    "Liability Date"
                ] = liability_date_edit

                liability_df.loc[
                    index,
                    "Liability Doc No"
                ] = liability_doc_edit

                liability_df.loc[
                    index,
                    "Invoice Number"
                ] = invoice_no_edit

                liability_df.loc[
                    index,
                    "Invoice Date"
                ] = invoice_date_edit

                liability_df.loc[
                    index,
                    "Taxable Amount"
                ] = taxable_edit

                liability_df.loc[
                    index,
                    "GST"
                ] = gst_edit

                liability_df.loc[
                    index,
                    "TDS"
                ] = tds_edit

                liability_df.loc[
                    index,
                    "Advance"
                ] = advance_edit

                liability_df.loc[
                    index,
                    "Other Deductions"
                ] = other_edit

                liability_df.loc[
                    index,
                    "Net Payable"
                ] = new_net_payable

                liability_df.to_excel(
                    LIABILITY_FILE,
                    index=False
                )

                audit_df = pd.read_excel(
                    AUDIT_FILE
                )

                audit_row = pd.DataFrame([{
                    "DateTime": datetime.now(),
                    "User": st.session_state.get(
                        "username",
                        "Unknown"
                    ),
                    "Action": "UPDATE",
                    "Module": "LIABILITY",
                    "BP_ID": row["BP_ID"],
                    "Old Value": str(old_row),
                    "New Value": str(
                        liability_df.loc[index].to_dict()
                    ),
                    "Details": ""
                }])

                audit_df = pd.concat(
                    [audit_df, audit_row],
                    ignore_index=True
                )

                audit_df.to_excel(
                    AUDIT_FILE,
                    index=False
                )

                st.success(
                    "Updated Successfully"
                )

                st.rerun()

        with col2:

            if (
                st.session_state.get(
                    "role"
                ) == "Admin"
            ):

                if st.button(
                    "Delete",
                    key=f"delete_liability_{index}"
                ):

                    old_row = row.to_dict()

                    liability_df = liability_df.drop(
                        index
                    )

                    liability_df.to_excel(
                        LIABILITY_FILE,
                        index=False
                    )

                    audit_df = pd.read_excel(
                        AUDIT_FILE
                    )

                    audit_row = pd.DataFrame([{
                        "DateTime": datetime.now(),
                        "User": st.session_state.get(
                            "username",
                            "Unknown"
                        ),
                        "Action": "DELETE",
                        "Module": "LIABILITY",
                        "BP_ID": row["BP_ID"],
                        "Old Value": str(old_row),
                        "New Value": "",
                        "Details": ""
                    }])

                    audit_df = pd.concat(
                        [audit_df, audit_row],
                        ignore_index=True
                    )

                    audit_df.to_excel(
                        AUDIT_FILE,
                        index=False
                    )

                    st.warning(
                        "Deleted Successfully"
                    )

                    st.rerun()

st.subheader("Liability Audit History")

audit_df = pd.read_excel(
    AUDIT_FILE
)

liability_audit = audit_df[
    audit_df["Module"] == "LIABILITY"
]

st.dataframe(
    liability_audit.sort_values(
        by="DateTime",
        ascending=False
    )
)