import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.title("SES Entry")

FILE = "data/ses_entries.xlsx"
AUDIT_FILE = "data/audit_log.xlsx"

# ---------------------------------------
# Create files if not exist
# ---------------------------------------

if not os.path.exists(FILE):
    pd.DataFrame(columns=[
        "BP_ID",
        "Company",
        "Vendor Code",
        "Vendor Name",
        "Project",
        "Expense Nature",
        "Capex/Opex",
        "PO Number",
        "SES Number"
    ]).to_excel(FILE, index=False)

if not os.path.exists(AUDIT_FILE):
    pd.DataFrame(columns=[
        "DateTime",
        "User",
        "Action",
        "Module",
        "BP_ID",
        "Details"
    ]).to_excel(AUDIT_FILE, index=False)

# ---------------------------------------
# Audit Function
# ---------------------------------------

def write_audit(user, action, bp_id, details):

    audit_df = pd.read_excel(AUDIT_FILE)

    audit_row = pd.DataFrame([{
        "DateTime": datetime.now(),
        "User": user,
        "Action": action,
        "Module": "SES",
        "BP_ID": bp_id,
        "Details": str(details)
    }])

    audit_df = pd.concat(
        [audit_df, audit_row],
        ignore_index=True
    )

    audit_df.to_excel(
        AUDIT_FILE,
        index=False
    )

# ---------------------------------------
# Load Master Data
# ---------------------------------------

company_df = pd.read_excel("data/company_master.xlsx")
vendor_df = pd.read_excel("data/vendor_master.xlsx")
project_df = pd.read_excel("data/project_master.xlsx")
expense_df = pd.read_excel("data/expense_master.xlsx")

ses_df = pd.read_excel(FILE)

# ---------------------------------------
# Generate BP ID
# ---------------------------------------

if len(ses_df) == 0:
    next_bp = "BP000001"
else:
    last_bp = str(ses_df.iloc[-1]["BP_ID"])
    last_num = int(last_bp.replace("BP", ""))
    next_bp = f"BP{last_num + 1:06d}"

# ---------------------------------------
# New SES Entry
# ---------------------------------------

st.subheader("Create SES Entry")

st.info(f"BP ID : {next_bp}")

company = st.selectbox(
    "Company",
    company_df["Company Name"].tolist(),
    key="company"
)

vendor_name = st.selectbox(
    "Vendor Name",
    vendor_df["Vendor Name"].tolist(),
    key="vendor"
)

vendor_code = vendor_df[
    vendor_df["Vendor Name"] == vendor_name
]["Vendor Code"].values[0]

project = st.selectbox(
    "Project",
    project_df["Project Name"].tolist(),
    key="project"
)

expense = st.selectbox(
    "Expense Nature",
    expense_df["Expense Nature"].tolist(),
    key="expense"
)

capex_opex = st.selectbox(
    "Capex/Opex",
    ["Capex", "Opex"],
    key="capex"
)

po_number = st.text_input(
    "PO Number",
    key="po"
)

ses_number = st.text_input(
    "SES Number",
    key="ses"
)

if st.button(
    "Save SES Entry",
    key="save_ses"
):

    new_record = {
        "BP_ID": next_bp,
        "Company": company,
        "Vendor Code": vendor_code,
        "Vendor Name": vendor_name,
        "Project": project,
        "Expense Nature": expense,
        "Capex/Opex": capex_opex,
        "PO Number": po_number,
        "SES Number": ses_number
    }

    ses_df = pd.concat(
        [ses_df, pd.DataFrame([new_record])],
        ignore_index=True
    )

    ses_df.to_excel(FILE, index=False)

    write_audit(
        st.session_state.get("username", "Unknown"),
        "CREATE",
        next_bp,
        new_record
    )

    st.success("SES Entry Saved")
    st.rerun()

# ---------------------------------------
# Existing Entries
# ---------------------------------------

st.subheader("Existing SES Entries")

ses_df = pd.read_excel(FILE)

for idx, row in ses_df.iterrows():

    with st.expander(
        f"{row['BP_ID']} | {row['Vendor Name']}"
    ):

        edit_po = st.text_input(
            "PO Number",
            value=str(row["PO Number"]),
            key=f"po_edit_{idx}"
        )

        edit_ses = st.text_input(
            "SES Number",
            value=str(row["SES Number"]),
            key=f"ses_edit_{idx}"
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "Update",
                key=f"update_{idx}"
            ):

                old_data = row.to_dict()

                ses_df.loc[idx, "PO Number"] = edit_po
                ses_df.loc[idx, "SES Number"] = edit_ses

                ses_df.to_excel(
                    FILE,
                    index=False
                )

                write_audit(
                    st.session_state.get(
                        "username",
                        "Unknown"
                    ),
                    "UPDATE",
                    row["BP_ID"],
                    {
                        "OLD": old_data,
                        "NEW": ses_df.loc[idx].to_dict()
                    }
                )

                st.success("Updated")
                st.rerun()

        with col2:

            if st.session_state.get("role") == "Admin":

                if st.button(
                    "Delete",
                    key=f"delete_{idx}"
                ):

                    write_audit(
                        st.session_state.get(
                            "username",
                            "Unknown"
                        ),
                        "DELETE",
                        row["BP_ID"],
                        row.to_dict()
                    )

                    ses_df = ses_df.drop(idx)

                    ses_df.to_excel(
                        FILE,
                        index=False
                    )

                    st.warning("Deleted")
                    st.rerun()

# ---------------------------------------
# Audit History
# ---------------------------------------

st.subheader("Audit History")

audit_df = pd.read_excel(AUDIT_FILE)

if len(audit_df) > 0:

    audit_df = audit_df[
        audit_df["Module"] == "SES"
    ]

    st.dataframe(
        audit_df.sort_values(
            by="DateTime",
            ascending=False
        )
    )