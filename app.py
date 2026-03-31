import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from analyzer import load_data, summary_stats, missing_values, correlations

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Data Analysis Dashboard",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Theme toggle ───────────────────────────────────────────────────────────────
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

col_title, col_toggle = st.columns([9, 1])
with col_title:
    st.title("Data Analysis Dashboard")
with col_toggle:
    st.session_state.dark_mode = st.toggle("Dark", value=st.session_state.dark_mode)

dark = st.session_state.dark_mode

# ── CSS ────────────────────────────────────────────────────────────────────────
if dark:
    bg        = "#0f1117"
    surface   = "#1a1d27"
    surface2  = "#22263a"
    text      = "#e8eaf0"
    subtext   = "#8b90a8"
    accent    = "#4f7cff"
    accent2   = "#00d4aa"
    border    = "#2e3248"
    success   = "#00c48c"
    info      = "#4f7cff"
    plot_bg   = "#1a1d27"
    plot_paper= "#1a1d27"
    plot_font = "#e8eaf0"
    plot_grid = "#2e3248"
else:
    bg        = "#f5f6fa"
    surface   = "#ffffff"
    surface2  = "#eef0f8"
    text      = "#1a1d27"
    subtext   = "#5c6080"
    accent    = "#3a63e8"
    accent2   = "#00b894"
    border    = "#dde1f0"
    success   = "#00b894"
    info      = "#3a63e8"
    plot_bg   = "#ffffff"
    plot_paper= "#ffffff"
    plot_font = "#1a1d27"
    plot_grid = "#dde1f0"

st.markdown(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

  html, body, [class*="css"] {{
      font-family: 'DM Sans', sans-serif;
      background-color: {bg};
      color: {text};
  }}

  /* Hide default Streamlit chrome */
  #MainMenu, footer, header {{ visibility: hidden; }}
  .block-container {{ padding: 2rem 3rem 4rem; max-width: 1400px; }}

  /* Title */
  h1 {{
      font-size: 1.75rem;
      font-weight: 600;
      letter-spacing: -0.02em;
      color: {text};
      margin-bottom: 0.25rem;
  }}

  /* Section headers */
  .section-header {{
      display: flex;
      align-items: center;
      gap: 0.6rem;
      margin: 2.5rem 0 1rem;
      padding-bottom: 0.6rem;
      border-bottom: 1px solid {border};
  }}
  .section-header h2 {{
      font-size: 0.9rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: {subtext};
      margin: 0;
  }}
  .section-dot {{
      width: 6px; height: 6px;
      border-radius: 50%;
      background: {accent};
      flex-shrink: 0;
  }}

  /* KPI cards */
  .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 1rem;
      margin: 1rem 0;
  }}
  .kpi-card {{
      background: {surface};
      border: 1px solid {border};
      border-radius: 10px;
      padding: 1.25rem 1.5rem;
      position: relative;
      overflow: hidden;
  }}
  .kpi-card::before {{
      content: '';
      position: absolute;
      top: 0; left: 0;
      width: 3px; height: 100%;
      background: {accent};
  }}
  .kpi-label {{
      font-size: 0.75rem;
      font-weight: 500;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: {subtext};
      margin-bottom: 0.4rem;
  }}
  .kpi-value {{
      font-size: 2rem;
      font-weight: 600;
      font-family: 'DM Mono', monospace;
      color: {text};
      line-height: 1;
  }}

  /* Insight cards */
  .insight-card {{
      background: {surface};
      border: 1px solid {border};
      border-left: 3px solid {accent2};
      border-radius: 8px;
      padding: 0.85rem 1.2rem;
      margin-bottom: 0.6rem;
      font-size: 0.9rem;
      color: {text};
  }}

  /* Dataframe overrides */
  .stDataFrame {{ border-radius: 8px; overflow: hidden; border: 1px solid {border}; }}

  /* Selectbox / file uploader */
  .stSelectbox > div > div,
  .stFileUploader > div {{
      background: {surface};
      border-color: {border};
      border-radius: 8px;
      color: {text};
  }}

  /* Plotly charts */
  .js-plotly-plot {{ border-radius: 10px; }}
</style>
""", unsafe_allow_html=True)


# ── Helper: render section header ──────────────────────────────────────────────
def section(title: str):
    st.markdown(f"""
        <div class="section-header">
            <div class="section-dot"></div>
            <h2>{title}</h2>
        </div>
    """, unsafe_allow_html=True)


# ── Helper: plotly layout defaults ─────────────────────────────────────────────
def style_fig(fig):
    fig.update_layout(
        paper_bgcolor=plot_paper,
        plot_bgcolor=plot_bg,
        font=dict(family="DM Sans", color=plot_font, size=12),
        margin=dict(l=20, r=20, t=30, b=20),
        xaxis=dict(gridcolor=plot_grid, linecolor=plot_grid),
        yaxis=dict(gridcolor=plot_grid, linecolor=plot_grid),
        colorway=[accent, accent2, "#f97316", "#a855f7", "#ec4899"],
    )
    return fig


# ── Upload ─────────────────────────────────────────────────────────────────────
uploaded_file = st.file_uploader("Upload a CSV file to begin", type=["csv"])

if uploaded_file:
    df = load_data(uploaded_file)

    # ── Dataset Preview ────────────────────────────────────────────────────────
    section("Dataset Preview")
    st.dataframe(df.head(), use_container_width=True)

    # ── KPI Cards ─────────────────────────────────────────────────────────────
    section("Key Metrics")
    rows       = df.shape[0]
    cols       = df.shape[1]
    missing_ct = int(df.isnull().sum().sum())

    st.markdown(f"""
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Rows</div>
                <div class="kpi-value">{rows:,}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Columns</div>
                <div class="kpi-value">{cols:,}</div>
            </div>
            <div class="kpi-card" style="border-left-color: {'#f97316' if missing_ct > 0 else accent2};">
                <div class="kpi-label">Missing Values</div>
                <div class="kpi-value">{missing_ct:,}</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # ── Statistical Summary ────────────────────────────────────────────────────
    section("Statistical Summary")
    st.dataframe(summary_stats(df), use_container_width=True)

    # ── Missing Values ────────────────────────────────────────────────────────
    section("Missing Values Analysis")
    st.dataframe(missing_values(df), use_container_width=True)

    # ── Correlation Heatmap ───────────────────────────────────────────────────
    section("Correlation Heatmap")
    corr = correlations(df)
    fig_corr = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="Blues",
        aspect="auto",
    )
    st.plotly_chart(style_fig(fig_corr), use_container_width=True)

    # ── Interactive Visualization ─────────────────────────────────────────────
    section("Interactive Visualization")
    column = st.selectbox("Select a column to visualize", df.columns)

    if df[column].dtype != "object":
        fig_vis = px.histogram(df, x=column, nbins=30, opacity=0.85)
    else:
        vc = df[column].value_counts().reset_index()
        vc.columns = [column, "count"]
        fig_vis = px.bar(vc, x=column, y="count")

    st.plotly_chart(style_fig(fig_vis), use_container_width=True)

    # ── Automatic Insights ────────────────────────────────────────────────────
    section("Automatic Insights")
    insights = []

    if df.isnull().sum().sum() > 0:
        insights.append("Dataset contains missing values that may require imputation before modelling.")

    if len(corr.columns) > 1:
        high_corr = corr.abs().unstack().sort_values(ascending=False)
        high_corr = high_corr[high_corr < 1].head(1)
        if not high_corr.empty:
            insights.append("A strong linear relationship was detected between one or more variable pairs.")

    if df.shape[0] > 1000:
        insights.append(f"Dataset has {df.shape[0]:,} rows — sufficient in size for machine learning workflows.")

    if insights:
        for insight in insights:
            st.markdown(f'<div class="insight-card">{insight}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="insight-card" style="border-left-color:{subtext};">No strong patterns detected in the current dataset.</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="insight-card" style="border-left-color:{accent2}; font-weight:500;">Analysis complete.</div>', unsafe_allow_html=True)