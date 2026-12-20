import streamlit as st
import pandas as pd

st.set_page_config(page_title="UoG Registrar - At-Risk Students", layout="wide")

# ============================
# 1. STAFF LOGIN (Simple)
# ============================
st.sidebar.title("🔐 Registrar Login")
staff_id = st.sidebar.text_input("Staff ID")
password = st.sidebar.text_input("Password", type="password")

# Demo login (change later if needed)
if staff_id == "REG001" and password == "uog2024":
    st.sidebar.success("✅ Login successful")

    st.title("🎓 University of Gondar - Registrar Dashboard")
    st.subheader("Early Identification of At-Risk Students")

    # ============================
    # 2. FILE UPLOAD
    # ============================
    uploaded_file = st.file_uploader("📂 Upload Student Data (Excel file)", type=["xlsx"])

    if uploaded_file is not None:
        # Load Excel file (skip 5 header rows, same as your file)
        df = pd.read_excel(uploaded_file, skiprows=5)

        # ============================
        # 3. DATA CLEANING (Chapter 2)
        # ============================
        df = df[df['GPA'].astype(str).str.upper() != 'T.F']  # Remove T.F
        df = df.dropna(subset=['GPA'])
        df['GPA'] = pd.to_numeric(df['GPA'])

        # Fix M/Male and F/Female
        df['Gender'] = df['Gender'].astype(str).str.strip().str.capitalize()
        df['Gender'] = df['Gender'].replace({'M': 'Male', 'F': 'Female'})

        # ============================
        # 4. RISK CLASSIFICATION (AI Logic)
        # ============================
        def classify_risk(gpa):
            if gpa < 2.0:
                return 'High Risk'
            elif gpa < 2.5:
                return 'Medium Risk'
            else:
                return 'Safe'

        df['Risk Status'] = df['GPA'].apply(classify_risk)

        # ============================
        # 5. SUMMARY METRICS
        # ============================
        st.markdown("---")
        st.subheader("📊 Summary")
        col1, col2, col3 = st.columns(3)

        total = len(df)
        high_risk = len(df[df['Risk Status'] == 'High Risk'])
        avg_gpa = df['GPA'].mean()

        col1.metric("Total Students", total)
        col2.metric("🚨 High Risk Students", high_risk)
        col3.metric("Average GPA", f"{avg_gpa:.2f}")

        # ============================
        # 6. FILTERS
        # ============================
        st.markdown("---")
        st.subheader("🔍 Filter Students")

        col_a, col_b, col_c = st.columns(3)

        dept = col_a.selectbox("Department", ["All"] + list(df['Department'].unique()))
        year = col_b.selectbox("Year", ["All"] + list(df['Year'].unique()))
        risk = col_c.selectbox("Risk Status", ["All", "High Risk", "Medium Risk", "Safe"])

        filtered = df.copy()
        if dept != "All":
            filtered = filtered[filtered['Department'] == dept]
        if year != "All":
            filtered = filtered[filtered['Year'] == year]
        if risk != "All":
            filtered = filtered[filtered['Risk Status'] == risk]

        # ============================
        # 7. SHOW AT-RISK LIST
        # ============================
        st.markdown("---")
        st.subheader(f"🚨 At-Risk Students ({len(filtered)} students found)")

        if len(filtered) == 0:
            st.warning("No students match your filters.")
        else:
            st.dataframe(filtered[['Gender', 'GPA', 'Department', 'Year', 'Risk Status']])

            # Download button
            csv = filtered.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download This List (CSV)",
                data=csv,
                file_name="at_risk_students.csv",
                mime="text/csv"
            )

    else:
        st.info("👆 Please upload the student Excel file to begin.")

else:
    st.warning("🔒 Please log in using the sidebar to access the Registrar Dashboard.")