import streamlit as st
import plotly.express as px
from analyzer import load_data, summary_stats, missing_values, correlations

st.set_page_config(page_title="Auto Data Dashboard")

st.title(" Automated Data Analysis Dashboard")

uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

if uploaded_file:

    df = load_data(uploaded_file)

    st.subheader("Dataset Preview")
    st.dataframe(df.head())

    st.subheader("Statistical Summary")
    st.dataframe(summary_stats(df))

    st.subheader("Missing Values")
    st.write(missing_values(df))

    st.subheader("Correlation Heatmap")
    corr = correlations(df)
    fig = px.imshow(corr, text_auto=True)
    st.plotly_chart(fig)

    st.subheader("Column Visualization")
    column = st.selectbox("Select Column", df.columns)

    if df[column].dtype != "object":
        fig = px.histogram(df, x=column)
    else:
        fig = px.bar(df[column].value_counts().reset_index(),
                     x="index", y=column)

    st.plotly_chart(fig)

    st.success("Analysis Completed ")