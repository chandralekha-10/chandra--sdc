
import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import date

# Page configuration
st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

FILE = "expenses.csv"

# Load existing data
def load_data():
    if os.path.exists(FILE):
        return pd.read_csv(FILE)
    return pd.DataFrame(
        columns=["Date", "Category", "Description", "Amount"]
    )

df = load_data()

# Title
st.title("💰 Personal Expense Tracker")
st.write("Manage your daily expenses easily.")

# Sidebar
st.sidebar.header("Add New Expense")

with st.sidebar.form("expense_form"):
    expense_date = st.date_input("Expense Date", date.today())

    category = st.selectbox(
        "Category",
        ["Food", "Travel", "Shopping", "Bills",
         "Entertainment", "Healthcare", "Other"]
    )

    description = st.text_input("Description")

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.0,
        step=10.0
    )

    submit = st.form_submit_button("Add Expense")

    if submit:
        if amount > 0:
            new_expense = pd.DataFrame([{
                "Date": str(expense_date),
                "Category": category,
                "Description": description,
                "Amount": amount
            }])

            df = pd.concat(
                [df, new_expense],
                ignore_index=True
            )

            df.to_csv(FILE, index=False)
            st.success("Expense added successfully!")
            st.rerun()
        else:
            st.error("Please enter a valid amount.")

# Dashboard
if not df.empty:

    df["Amount"] = pd.to_numeric(df["Amount"])

    total = df["Amount"].sum()
    average = df["Amount"].mean()
    highest = df["Amount"].max()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Expenses", f"₹{total:,.2f}")
    col2.metric("Average Expense", f"₹{average:,.2f}")
    col3.metric("Highest Expense", f"₹{highest:,.2f}")

    st.divider()

    # Expense history
    st.subheader("📋 Expense History")

    selected_category = st.selectbox(
        "Filter by Category",
        ["All"] + sorted(df["Category"].unique().tolist())
    )

    filtered_df = df.copy()

    if selected_category != "All":
        filtered_df = filtered_df[
            filtered_df["Category"] == selected_category
        ]

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    # Charts
    st.subheader("📊 Expense Analysis")

    category_data = df.groupby(
        "Category", as_index=False
    )["Amount"].sum()

    col1, col2 = st.columns(2)

    with col1:
        fig = px.pie(
            category_data,
            values="Amount",
            names="Category",
            title="Category-wise Expenses",
            hole=0.4
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            category_data,
            x="Category",
            y="Amount",
            title="Expenses by Category",
            color="Category"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Download CSV
    st.download_button(
        "⬇️ Download Expense Report",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="expense_report.csv",
        mime="text/csv"
    )

    # Delete all records
    if st.button("🗑️ Delete All Expenses"):
        os.remove(FILE)
        st.success("All expenses deleted!")
        st.rerun()

else:
    st.info("No expenses added yet. Add your first expense using the sidebar.")
