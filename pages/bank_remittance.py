import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.title("Bank Remittance Entry")

BANK_FILE = "data/bank_remittance.xlsx"
PAYMENT_FILE = "data/payment_entries.xlsx"
AUDIT_FILE = "data/audit_log.xlsx"

# --------------------------------
# Create File
# --------------------------------

if not os.path.exists(BANK_FILE):

    pd.DataFrame(columns=[
        "BP_ID",
        "Payment Doc No",
        "Payment Amount",
        "Mode",
        "Cheque No",
        "Cheque Date",
        "Bank Cleared Date",
        "Remarks"
    ]).to_excel(BANK_FILE, index=False)

# --------------------------------
# Load Data
# --------------------------------

payment_df = pd.read_excel(PAYMENT_FILE)
bank_df = pd.read_excel(BANK_FILE)

# --------------------------------
# Create Remittance
# --------------------------------

st.subheader("Create Bank Remittance")

payment_doc = st.selectbox(
    "Payment Document Number",
    payment_df["Payment Doc No"].astype(str).unique()
)

payment_row = payment_df[
    payment_df["Payment Doc No"].astype(str)
    == str(payment_doc)
].iloc[0]

bp_id = payment_row["BP_ID"]
payment_amount = payment_row["Payment Amount"]

st.info(f"BP ID : {bp_id}")
st.info(f"Payment Amount : {payment_amount:,.2f}")

mode = st.selectbox(
    "Mode",
    ["H2H", "Cheque"]
)

cheque_no = ""
cheque_date = None

if mode == "Cheque":

    cheque_no = st.text_input(
        "Cheque Number"
    )

    cheque_date = st.date_input(
        "Cheque Date"
    )

bank_cleared_date = st.date_input(
    "Bank Cleared Date"
)

remarks = st.text_input(
    "Remarks"
)

if st.button(
    "Save Remittance",
    key="save_remittance"
):

    new_row = pd.DataFrame([{
        "BP_ID": bp_id,
        "Payment Doc No": payment_doc,
        "Payment Amount": payment_amount,
        "Mode": mode,
        "Cheque No": cheque_no,
        "Cheque Date": cheque_date,
        "Bank Cleared Date": bank_cleared_date,
        "Remarks": remarks
    }])

    bank_df = pd.concat(
        [bank_df, new_row],
        ignore_index=True
    )

    bank_df.to_excel(
        BANK_FILE,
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
        "Module": "BANK",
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
        "Bank Remittance Saved"
    )

    st.rerun()

# --------------------------------
# Existing Entries
# --------------------------------

st.subheader("Existing Bank Remittance")

for index, row in bank_df.iterrows():

    with st.expander(
        f"{row['Payment Doc No']} | {row['Mode']}"
    ):

        mode_edit = st.selectbox(
            "Mode",
            ["H2H", "Cheque"],
            index=0 if row["Mode"] == "H2H" else 1,
            key=f"mode_{index}"
        )

        cheque_no_edit = st.text_input(
            "Cheque No",
            value=str(row["Cheque No"]),
            key=f"cheque_no_{index}"
        )

        cleared_edit = st.date_input(
            "Bank Cleared Date",
            key=f"clear_date_{index}"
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
                key=f"update_bank_{index}"
            ):

                old_row = row.to_dict()

                bank_df.loc[
                    index,
                    "Mode"
                ] = mode_edit

                bank_df.loc[
                    index,
                    "Cheque No"
                ] = cheque_no_edit

                bank_df.loc[
                    index,
                    "Bank Cleared Date"
                ] = cleared_edit

                bank_df.loc[
                    index,
                    "Remarks"
                ] = remarks_edit

                bank_df.to_excel(
                    BANK_FILE,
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
                    "Module": "BANK",
                    "BP_ID": row["BP_ID"],
                    "Old Value": str(old_row),
                    "New Value": str(
                        bank_df.loc[index].to_dict()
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

            if st.session_state.get(
                "role"
            ) == "Admin":

                if st.button(
                    "Delete",
                    key=f"delete_bank_{index}"
                ):

                    old_row = row.to_dict()

                    bank_df = bank_df.drop(
                        index
                    )

                    bank_df.to_excel(
                        BANK_FILE,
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
                        "Module": "BANK",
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

st.subheader("Bank Audit History")

audit_df = pd.read_excel(
    AUDIT_FILE
)

bank_audit = audit_df[
    audit_df["Module"] == "BANK"
]

st.dataframe(
    bank_audit.sort_values(
        by="DateTime",
        ascending=False
    )
)