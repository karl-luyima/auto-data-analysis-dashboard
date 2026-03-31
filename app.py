import streamlit as st
import plotly.express as px
import pandas as pd
from analyzer import load_data, summary_stats, missing_values, correlations

st.set_page_config(page_title="Auto Data Dashboard", layout="wide")

st.title(" Automated Data Analysis Dashboard")

uploaded_file = st.file_uploader("Upload CSV Dataset", type=["csv"])

if uploaded_file:

    df = load_data(uploaded_file)

    # ---------------------------
    # DATA PREVIEW
    # ---------------------------
    st.header("Dataset Preview")
    st.dataframe(df.head())

    # ---------------------------
    # KPI SECTION
    # ---------------------------
    st.header("Key Dataset Metrics")

    col1, col2, col3 = st.columns(3)

    col1.metric("Rows", df.shape[0])
    col2.metric("Columns", df.shape[1])
    col3.metric("Missing Values", df.isnull().sum().sum())

    # ---------------------------
    # STATISTICS
    # ---------------------------
    st.header("Statistical Summary")
    st.dataframe(summary_stats(df))

    # ---------------------------
    # MISSING VALUES
    # ---------------------------
    st.header("Missing Values Analysis")
    missing = missing_values(df)
    st.write(missing)

    # ---------------------------
    # CORRELATION
    # ---------------------------
    st.header("Correlation Heatmap")

    corr = correlations(df)
    fig = px.imshow(corr, text_auto=True)
    st.plotly_chart(fig, use_container_width=True)

    # ---------------------------
    # VISUALIZATION
    # ---------------------------
    st.header("Interactive Visualization")

    column = st.selectbox("Select Column", df.columns)

    if df[column].dtype != "object":
    fig = px.histogram(df, x=column)
else:
    vc = df[column].value_counts().reset_index()
    vc.columns = [column, 'count']  # rename columns
    fig = px.bar(vc, x=column, y='count')

    st.plotly_chart(fig, use_container_width=True)

    # ---------------------------
    # AUTO INSIGHTS
    # ---------------------------
    st.header(" Automatic Insights")

    insights = []

    if df.isnull().sum().sum() > 0:
        insights.append("Dataset contains missing values.")

    if len(corr.columns) > 1:
        high_corr = corr.abs().unstack().sort_values(ascending=False)
        high_corr = high_corr[high_corr < 1].head(1)

        if not high_corr.empty:
            insights.append(
                f"Strong relationship detected between variables."
            )

    if df.shape[0] > 1000:
        insights.append("Large dataset detected — suitable for machine learning.")

    if insights:
        for i in insights:
            st.success(i)
    else:
        st.info("No strong patterns detected.")

    st.success("Analysis Completed ")