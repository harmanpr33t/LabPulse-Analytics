import pandas as pd
import streamlit as st
from db import get_connection, init_and_load_db
from queries import PRESET_QUERIES, export_reports, run_query

st.set_page_config(
    page_title="LabPulse Analytics — Diagnostic Lab Operations & SQL Explorer",
    page_icon="🧪",
    layout="wide",
)

init_and_load_db()

st.title("🧪 LabPulse Analytics — Diagnostic Lab Operations & SQL Explorer")
st.caption("Interactive diagnostic sample analytics, branch & test filters, CSV export, and live SQL query execution.")

with get_connection() as conn:
    df = pd.read_sql_query("SELECT * FROM lab_samples", conn)

st.sidebar.header("Filters & Actions")
if st.sidebar.button("Refresh Database & CSV Reports"):
    export_reports()
    st.sidebar.success("Database & reports refreshed!")

branches = sorted(df["branch_name"].unique().tolist())
panels = sorted(df["test_panel"].unique().tolist())
channels = sorted(df["collection_channel"].unique().tolist())

sel_branches = st.sidebar.multiselect("Branch", options=branches, default=branches)
sel_panels = st.sidebar.multiselect("Test Panel", options=panels, default=panels)
sel_channels = st.sidebar.multiselect("Collection Channel", options=channels, default=channels)

filtered = df[
    df["branch_name"].isin(sel_branches if sel_branches else branches)
    & df["test_panel"].isin(sel_panels if sel_panels else panels)
    & df["collection_channel"].isin(sel_channels if sel_channels else channels)
].copy()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Samples", f"{len(filtered):,}")
m2.metric("Total Revenue (₹)", f"₹{filtered['test_fee'].sum():,.0f}")
m3.metric("Avg Turnaround (Hrs)", f"{filtered['turnaround_hours'].mean():.1f}h" if not filtered.empty else "0.0h")
m4.metric("SLA Compliance", f"{100.0 * filtered['sla_met'].mean():.1f}%" if not filtered.empty else "0.0%")

tab1, tab2, tab3 = st.tabs([
    "📊 Overview & Charts",
    "💻 Live SQL Query Runner",
    "📋 Sample Records & Export",
])

with tab1:
    c_left, c_right = st.columns(2)
    with c_left:
        st.subheader("Revenue by Branch (₹)")
        branch_rev = (
            filtered.groupby("branch_name", as_index=False)["test_fee"]
            .sum()
            .sort_values("test_fee", ascending=False)
            .set_index("branch_name")
        )
        st.bar_chart(branch_rev)

    with c_right:
        st.subheader("Avg Turnaround Time by Test Panel (Hours)")
        panel_tat = (
            filtered.groupby("test_panel", as_index=False)["turnaround_hours"]
            .mean()
            .sort_values("turnaround_hours", ascending=False)
            .set_index("test_panel")
        )
        st.bar_chart(panel_tat)

    st.subheader("Branch Performance Summary")
    branch_summary = (
        filtered.groupby("branch_name", as_index=False)
        .agg(
            samples=("sample_id", "count"),
            revenue_inr=("test_fee", "sum"),
            avg_tat_hrs=("turnaround_hours", "mean"),
            sla_pct=("sla_met", lambda s: round(100.0 * s.mean(), 1)),
            sla_breaches=("sla_met", lambda s: int((s == 0).sum())),
        )
        .sort_values("revenue_inr", ascending=False)
    )
    st.dataframe(branch_summary, use_container_width=True)

with tab2:
    st.subheader("Run Preset or Custom SQL Queries")
    choice = st.selectbox("Choose a Preset Query", options=list(PRESET_QUERIES.keys()))
    if "sql_box" not in st.session_state or st.session_state.get("active_preset") != choice:
        st.session_state["sql_box"] = PRESET_QUERIES[choice].strip()
        st.session_state["active_preset"] = choice

    sql_input = st.text_area("SQL Query Editor (SELECT)", height=180, key="sql_box")
    if st.button("Run SQL Query", type="primary"):
        try:
            res_df = run_query(sql_input)
            st.success(f"Returned {len(res_df):,} rows")
            st.dataframe(res_df, use_container_width=True)
            st.download_button(
                "Download SQL Result CSV",
                data=res_df.to_csv(index=False).encode("utf-8"),
                file_name="labpulse_analytics_sql_result.csv",
                mime="text/csv",
            )
        except Exception as err:
            st.error(f"Query error: {err}")

with tab3:
    st.subheader("Filtered Lab Samples")
    st.dataframe(filtered.head(500), use_container_width=True)
    st.download_button(
        "Download Filtered Samples CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="labpulse_analytics_filtered_samples.csv",
        mime="text/csv",
    )
