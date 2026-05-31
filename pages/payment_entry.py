import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.title("Payment Entry")

PAYMENT_FILE = "data/payment_entries.xlsx"
LIABILITY_FILE = "data/liability_entries.xlsx"
AUDIT_FILE = "data/audit_log.xlsx"

# --------------------------------
# Create Payment File
# --------------------------------

if not os.path.exists(PAYMENT_FILE):

    pd.DataFrame(columns=[
        "BP_ID",
        "Invoice Number",
        "Payment Date",
        "Payment Doc No",
        "Payment Amount",
        "Remarks"
    ]).to_excel(PAYMENT_FILE, index=False)

# --------------------------------
# Load Data
# --------------------------------

liability_df = pd.read_excel(LIABILITY_FILE)
payment_df = pd.read_excel(PAYMENT_FILE)

# --------------------------------
# Create Payment
# --------------------------------

st.subheader("Create Payment Entry")

bp_id = st.selectbox(
    "BP ID",
    liability_df["BP_ID"].tolist()
)

invoice_row = liability_df[
    liability_df["BP_ID"] == bp_id
].iloc[0]

invoice_no = invoice_row["Invoice Number"]

invoice_value = float(
    invoice_row["Net Payable"]
)

paid_amount = payment_df[
    payment_df["BP_ID"] == bp_id
]["Payment Amount"].sum()

outstanding = invoice_value - paid_amount

st.info(f"Invoice Number : {invoice_no}")
st.info(f"Invoice Value : {invoice_value:,.2f}")
st.info(f"Paid Till Date : {paid_amount:,.2f}")
st.success(f"Outstanding : {outstanding:,.2f}")

payment_date = st.date_input(
    "Payment Date"
)

payment_doc = st.text_input(
    "Payment Document Number"
)

payment_amount = st.number_input(
    "Payment Amount",
    min_value=0.0
)

remarks = st.text_input(
    "Remarks"
)

if st.button(
    "Save Payment",
    key="save_payment"
):

    if payment_amount > outstanding:

        st.error(
            "Payment exceeds outstanding amount"
        )

    else:

        new_row = pd.DataFrame([{
            "BP_ID": bp_id,
            "Invoice Number": invoice_no,
            "Payment Date": payment_date,
            "Payment Doc No": payment_doc,
            "Payment Amount": payment_amount,
            "Remarks": remarks
        }])

        payment_df = pd.concat(
            [payment_df, new_row],
            ignore_index=True
        )

        payment_df.to_excel(
            PAYMENT_FILE,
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
            "Action": "CREATE",
            "Module": "PAYMENT",
            "BP_ID": bp_id,
            "Old Value": "",
            "New Value": str(
                new_row.iloc[0].to_dict()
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
            "Payment Saved Successfully"
        )

        st.rerun()

# --------------------------------
# Existing Payments
# --------------------------------

st.subheader("Existing Payments")

for index, row in payment_df.iterrows():

    with st.expander(
        f"{row['BP_ID']} | {row['Payment Doc No']}"
    ):

        payment_date_edit = st.date_input(
            "Payment Date",
            value=pd.to_datetime(
                row["Payment Date"]
            ),
            key=f"pay_date_{index}"
        )

        payment_doc_edit = st.text_input(
            "Payment Doc No",
            value=str(row["Payment Doc No"]),
            key=f"pay_doc_{index}"
        )

        payment_amount_edit = st.number_input(
            "Payment Amount",
            min_value=0.0,
            value=float(
                row["Payment Amount"]
            ),
            key=f"pay_amt_{index}"
        )

        remarks_edit = st.text_input(
            "Remarks",
            value=str(row["Remarks"]),
            key=f"remarks_{index}"
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "Update",
                key=f"update_payment_{index}"
            ):
                
                

                old_row = row.to_dict()

                payment_df.loc[
                    index,
                    "Payment Date"
                ] = payment_date_edit

                payment_df.loc[
                    index,
                    "Payment Doc No"
                ] = payment_doc_edit

                payment_df.loc[
                    index,
                    "Payment Amount"
                ] = payment_amount_edit

                payment_df.loc[
                    index,
                    "Remarks"
                ] = remarks_edit

                payment_df.to_excel(
                    PAYMENT_FILE,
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
                    "Module": "PAYMENT",
                    "BP_ID": row["BP_ID"],
                    "Old Value": str(old_row),
                    "New Value": str(
                        payment_df.loc[index].to_dict()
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
                    key=f"delete_payment_{index}"
                ):

                    old_row = row.to_dict()

                    payment_df = payment_df.drop(
                        index
                    )

                    payment_df.to_excel(
                        PAYMENT_FILE,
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
                        "Module": "PAYMENT",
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

# --------------------------------
# Audit History
# --------------------------------

st.subheader("Payment Audit History")

audit_df = pd.read_excel(
    AUDIT_FILE
)

payment_audit = audit_df[
    audit_df["Module"] == "PAYMENT"
]

st.dataframe(
    payment_audit.sort_values(
        by="DateTime",
        ascending=False
    )
)