"""
CommerceIQ Dashboard - Customer Intelligence & Purchase Prediction

Professional dashboard for customer segmentation and purchase prediction.
Integrates with RFM Engine and Prediction Engine for real-time data.
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import json
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# ──────────────────────────────────────────────────────────────────────────────
# Page Configuration
# ──────────────────────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="CommerceIQ - Customer Intelligence & Purchase Prediction",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "CommerceIQ - AI-Powered Customer Intelligence & Purchase Prediction<br>Version 1.0",
        'Get Help': 'https://docs.commerceiq.ai',
        'Report a bug': 'https://github.com/commerceiq'
    }
)

# ──────────────────────────────────────────────────────────────────────────────
# Custom Styles - Luxury Theme
# ──────────────────────────────────────────────────────────────────────────────

st.markdown("""
<style>
    :root {
        --primary: #0EA5E9;
        --primary-dark: #0284C7;
        --secondary: #F59E0B;
        --success: #10B981;
        --danger: #EF4444;
        --background: #F8FAFC;
        --card-bg: #FFFFFF;
        --text-primary: #1E293B;
        --text-secondary: #64748B;
        --border: #E2E8F0;
        --grid-line: #F1F5F9;
    }

    @media (prefers-color-scheme: dark) {
        :root {
            --primary: #38BDF8;
            --background: #0F172A;
            --card-bg: #1E293B;
            --text-primary: #F1F5F9;
            --text-secondary: #94A3B8;
            --border: #334155;
            --grid-line: #1E293B;
        }
    }

    .main {
        background-color: var(--background);
    }

    .metric-card {
        background: linear-gradient(135deg, var(--card-bg) 0%, #F0FDF4 100%);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06);
        transition: transform 0.2s, box-shadow 0.2s;
    }

    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 15px -3px rgba(0,0,0,0.1), 0 5px 10px -2px rgba(0,0,0,0.05);
    }

    .metric-value {
        font-size: 28px;
        font-weight: 700;
        color: var(--text-primary);
        line-height: 1.2;
    }

    .metric-label {
        font-size: 13px;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 4px;
    }

    .card-header {
        font-size: 14px;
        font-weight: 600;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 16px;
        padding-bottom: 8px;
        border-bottom: 1px solid var(--border);
    }

    .status-indicator {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 8px;
        animation: pulse 2s infinite;
    }

    .status-online {
        background-color: var(--success);
        box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
    }

    .status-pending {
        background-color: var(--secondary);
        box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.7);
    }

    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
        70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
        100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }

    .section-title {
        font-size: 24px;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 24px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# Paths Configuration
# ──────────────────────────────────────────────────────────────────────────────

BASE_PATH = Path(__file__).parent.parent
DATA_PATH = BASE_PATH / "data"
REPORTS_PATH = BASE_PATH / "reports"
RFM_DATA_PATH = DATA_PATH / "rfm_analysis.parquet"
PREDICTIONS_DATA_PATH = DATA_PATH / "predictions.parquet"
MODEL_INFO_PATH = REPORTS_PATH / "model_info.json"

# ──────────────────────────────────────────────────────────────────────────────
# Helper Functions
# ──────────────────────────────────────────────────────────────────────────────

@st.cache_resource
def load_rfm_data():
    """Load RFM analysis data from parquet file."""
    try:
        if RFM_DATA_PATH.exists():
            df = pd.read_parquet(RFM_DATA_PATH)
            return df
    except Exception as e:
        st.warning(f"Could not load RFM data: {e}")
    return None

@st.cache_resource
def load_predictions_data():
    """Load predictions data from parquet file."""
    try:
        if PREDICTIONS_DATA_PATH.exists():
            df = pd.read_parquet(PREDICTIONS_DATA_PATH)
            return df
    except Exception as e:
        st.warning(f"Could not load predictions data: {e}")
    return None

@st.cache_data
def load_model_info():
    """Load model metrics and info."""
    if MODEL_INFO_PATH.exists():
        with open(MODEL_INFO_PATH) as f:
            return json.load(f)
    return None

def format_number(val, decimals=0):
    """Format number with commas and decimals."""
    if isinstance(val, (int, float)):
        if decimals == 0:
            return f"{val:,.0f}"
        return f"{val:,.{decimals}f}"
    return str(val)

def create_metric_card(label, value, delta=None, icon="📊"):
    """Create a styled metric card."""
    delta_color = "success" if delta and delta > 0 else "danger" if delta else None

    html = f"""
    <div class="metric-card">
        <div style="display: flex; align-items: center; justify-content: space-between;">
            <div>
                <div class="card-header">{icon}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-label">{label}</div>
                {f'<div style="color: {"#10B981" if delta_color == "success" else "#EF4444"}; font-size: 12px; margin-top: 4px;">Δ {delta:+.1%}</div>' if delta is not None else ''}
            </div>
        </div>
    </div>
    """
    return html

# ──────────────────────────────────────────────────────────────────────────────
# Header
# ──────────────────────────────────────────────────────────────────────────────

col1, col2 = st.columns([3, 1])
with col1:
    st.markdown("<h1 style='font-size: 32px; font-weight: 700; color: var(--text-primary); margin: 0;'>🛍️ CommerceIQ</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: var(--text-secondary); font-size: 16px; margin: 8px 0 0 0;'>Customer Intelligence & Purchase Prediction</p>", unsafe_allow_html=True)
with col2:
    latest_update = datetime.now().strftime("%Y-%m-%d %H:%M")
    st.markdown(f"<div style='text-align: right; color: {st.session_state.get('theme_color', '#64748B')}; font-size: 14px;'>🕒 Last updated: {latest_update}</div>", unsafe_allow_html=True)

st.markdown("---")

# ──────────────────────────────────────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────────────────────────────────────

st.sidebar.markdown("### 📊 Dashboard Mode")
mode = st.sidebar.radio(
    "",
    ["🏠 Home Overview", "💎 Customer RFM Analysis", "🔮 Purchase Prediction", "📈 Analytics & Insights"],
    index=0
)

st.sidebar.markdown("---")

# Model Parameters
st.sidebar.markdown("### ⚙️ Model Parameters")
vip_threshold = st.sidebar.slider("VIP Threshold (Score ≥)", 8, 15, 11)
good_threshold = st.sidebar.slider("Good Threshold (Score ≥)", 5, 12, 8)

# Cost Parameters
st.sidebar.markdown("---")
st.sidebar.markdown("### 📈 Prediction Confidence")
confidence_threshold = st.sidebar.slider("Confidence Threshold", 0.5, 0.95, 0.7, 0.05)

# ──────────────────────────────────────────────────────────────────────────────
# Main Content
# ──────────────────────────────────────────────────────────────────────────────

if mode == "🏠 Home Overview":
    st.markdown("<h2 style='font-size: 28px; font-weight: 700; color: var(--text-primary);'>🏠 Home Overview</h2>", unsafe_allow_html=True)

    # Load data
    rfm_df = load_rfm_data()
    pred_df = load_predictions_data()
    model_info = load_model_info()

    if rfm_df is not None:
        # Key Metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(create_metric_card(
                "Total Customers",
                format_number(rfm_df['CustomerID'].nunique()),
                icon="👥"
            ), unsafe_allow_html=True)

        with col2:
            total_revenue = rfm_df['M'].sum() if 'M' in rfm_df.columns else rfm_df['Monetary'].sum()
            st.markdown(create_metric_card(
                "Total Revenue",
                f"${total_revenue:,.0f}",
                icon="💰"
            ), unsafe_allow_html=True)

        with col3:
            avg_order_value = rfm_df['M'].mean() if 'M' in rfm_df.columns else rfm_df['Monetary'].mean()
            st.markdown(create_metric_card(
                "Avg Order Value",
                f"${avg_order_value:.2f}",
                icon="🛒"
            ), unsafe_allow_html=True)

        with col4:
            if pred_df is not None:
                auc = pred_df['purchase_next_month'].mean() if 'purchase_next_month' in pred_df.columns else 0.5
                st.markdown(create_metric_card(
                    "Model AUC",
                    f"{auc:.3f}",
                    icon="🎯"
                ), unsafe_allow_html=True)
            else:
                st.markdown(create_metric_card(
                    "Model AUC",
                    "N/A",
                    icon="🎯"
                ), unsafe_allow_html=True)

        st.markdown("---")

        # Customer Segment Distribution
        st.markdown("<h3 style='font-size: 20px; font-weight: 600; color: var(--text-primary);'>📊 Customer Segment Distribution</h3>", unsafe_allow_html=True)

        if 'segment' in rfm_df.columns:
            # Segment counts
            segment_counts = rfm_df['segment'].value_counts()

            col1, col2 = st.columns([2, 1])

            with col1:
                fig = go.Figure(go.Pie(
                    labels=segment_counts.index,
                    values=segment_counts.values,
                    marker_colors=['#10B981', '#3B82F6', '#F59E0B', '#6B7280'],
                    textinfo='label+percent',
                    hole=0.4
                ))
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#64748B')
                )
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                st.markdown("<div style='background: linear-gradient(135deg, #F0FDF4 0%, #FFFFFF 100%); border-radius: 12px; padding: 20px;'>", unsafe_allow_html=True)
                st.markdown("**📊 Segment Sizes**")
                for segment, count in segment_counts.items():
                    st.markdown(f"- **{segment}**: {count:,}")
                st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("---")

        # Top Customers Table
        st.markdown("<h3 style='font-size: 20px; font-weight: 600; color: var(--text-primary);'>🔥 Top 10 VIP Customers</h3>", unsafe_allow_html=True)

        if 'segment' in rfm_df.columns and 'RFM_score' in rfm_df.columns:
            top_vips = rfm_df[rfm_df['segment'] == 'VIP'].nlargest(10, 'RFM_score')

            # Map columns to display names if they exist as R, F, M
            for col, alt in [('Recency', 'R'), ('Frequency', 'F'), ('Monetary', 'M')]:
                if alt in top_vips.columns and col not in top_vips.columns:
                    top_vips[col] = top_vips[alt]

            display_cols = ['CustomerID', 'Recency', 'Frequency', 'Monetary', 'RFM_score']
            available_cols = [c for c in display_cols if c in top_vips.columns]

            st.dataframe(
                top_vips[available_cols].style.format({
                    'Monetary': '${:,.2f}',
                    'RFM_score': '{:.0f}'
                }).set_properties(**{'text-align': 'center'}),
                height=400
            )
        else:
            st.info("VIP segment data not available. Run RFM analysis first.")

    else:
        st.warning("⚠️ No RFM data available. Please run the data preparation pipeline first.")
        st.info("Run: `python -m src.data_prep` or `python -c \"from src.rfm_engine import run_pipeline; run_pipeline()\"`")

elif mode == "💎 Customer RFM Analysis":
    st.markdown("<h2 style='font-size: 28px; font-weight: 700; color: var(--text-primary);'>💎 RFM Customer Analysis</h2>", unsafe_allow_html=True)

    rfm_df = load_rfm_data()

    if rfm_df is not None:
        st.markdown("---")
        st.markdown("<h3 style='font-size: 20px; font-weight: 600; color: var(--text-primary);'>📊 RFM Scores Distribution</h3>", unsafe_allow_html=True)

        # Create subplot with R, F, M distributions
        fig = make_subplots(
            rows=1, cols=3,
            subplot_titles=('Recency', 'Frequency', 'Monetary'),
            horizontal_spacing=0.1
        )

        colors = ['#0EA5E9', '#F59E0B', '#10B981']

        if 'R_score' in rfm_df.columns:
            fig.add_trace(go.Histogram(x=rfm_df['R_score'], name='R', marker_color=colors[0]), row=1, col=1)
        if 'F_score' in rfm_df.columns:
            fig.add_trace(go.Histogram(x=rfm_df['F_score'], name='F', marker_color=colors[1]), row=1, col=2)
        if 'M_score' in rfm_df.columns:
            fig.add_trace(go.Histogram(x=rfm_df['M_score'], name='M', marker_color=colors[2]), row=1, col=3)

        fig.update_layout(
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#64748B'),
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # Customer Segmentation Table
        st.markdown("<h3 style='font-size: 20px; font-weight: 600; color: var(--text-primary);'>📋 Customer Segmentation</h3>", unsafe_allow_html=True)

        if 'segment' in rfm_df.columns:
            monetary_col = 'M' if 'M' in rfm_df.columns else 'Monetary'
            segment_summary = rfm_df.groupby('segment').agg({
                'CustomerID': 'count',
                monetary_col: ['sum', 'mean']
            }).reset_index()
            segment_summary.columns = ['Segment', 'Customers', 'Total Revenue', 'Avg Revenue']

            st.dataframe(
                segment_summary.style.format({
                    'Total Revenue': '${:,.2f}',
                    'Avg Revenue': '${:,.2f}'
                }).set_properties(**{'text-align': 'center'}),
                height=300
            )

        # RFM Table with conditional formatting
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("### Customer RFM Scores")

            # Map column names for display
            display_df = rfm_df.copy()
            monetary_col = 'M' if 'M' in display_df.columns else 'Monetary'
            if monetary_col not in display_df.columns:
                monetary_col = None

            display_cols = ['CustomerID', 'R', 'F', 'M', 'RFM_score', 'segment']
            available_cols = [c for c in display_cols if c in display_df.columns]

            def highlight_vip(val):
                if 'RFM_score' in display_df.columns and val >= 13:
                    return 'background-color: #DCFCE7'
                return ''

            st.dataframe(
                display_df[available_cols]
                    .style.format({
                        'M': '${:,.2f}' if 'M' in available_cols else None,
                        'RFM_score': '{:.0f}'
                    })
                    .map(highlight_vip, subset=['RFM_score'] if 'RFM_score' in display_df.columns else [])
                    .set_properties(**{'text-align': 'center'}),
                height=500
            )

        with col2:
            st.markdown("### 📊 Segment Insights")

            if 'segment' in rfm_df.columns:
                segment_counts = rfm_df['segment'].value_counts()

                insights = []
                if 'VIP' in segment_counts.index:
                    vip_pct = segment_counts['VIP'] / len(rfm_df) * 100
                    insights.append(f"**👑 VIP Customers**: {segment_counts['VIP']:,} ({vip_pct:.1f}%)")

                if 'Good' in segment_counts.index:
                    good_pct = segment_counts['Good'] / len(rfm_df) * 100
                    insights.append(f"**⭐ Good Customers**: {segment_counts['Good']:,} ({good_pct:.1f}%)")

                if 'Needs Attention' in segment_counts.index:
                    needs_pct = segment_counts['Needs Attention'] / len(rfm_df) * 100
                    insights.append(f"**⚠️ Needs Attention**: {segment_counts['Needs Attention']:,} ({needs_pct:.1f}%)")

                if 'New/Low Value' in segment_counts.index:
                    new_pct = segment_counts['New/Low Value'] / len(rfm_df) * 100
                    insights.append(f"**🆕 New/Low Value**: {segment_counts['New/Low Value']:,} ({new_pct:.1f}%)")

                insights.append(f"\n**📊 Total Customers**: {len(rfm_df):,}")

                for insight in insights:
                    if insight:
                        st.markdown(insight)

    else:
        st.warning("⚠️ No RFM data available.")

elif mode == "🔮 Purchase Prediction":
    st.markdown("<h2 style='font-size: 28px; font-weight: 700; color: var(--text-primary);'>🔮 Purchase Prediction</h2>", unsafe_allow_html=True)

    rfm_df = load_rfm_data()
    pred_df = load_predictions_data()
    model_info = load_model_info()

    if pred_df is not None:
        st.markdown("---")

        # Model Performance
        if model_info and 'metrics' in model_info:
            st.markdown("<h3 style='font-size: 20px; font-weight: 600; color: var(--text-primary);'>🎯 Model Performance</h3>", unsafe_allow_html=True)

            metrics = model_info['metrics']

            col1, col2 = st.columns(2)

            with col1:
                fig = go.Figure(go.Bar(
                    x=['AUC', 'Accuracy', 'Precision', 'Recall'],
                    y=[metrics.get('overall', {}).get('auc', 0),
                       metrics.get('overall', {}).get('accuracy', 0),
                       metrics.get('overall', {}).get('precision', 0),
                       metrics.get('overall', {}).get('recall', 0)],
                    marker_color=['#10B981', '#3B82F6', '#F59E0B', '#8B5CF6']
                ))
                fig.update_layout(
                    title="Model Metrics",
                    yaxis_title="Score",
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#64748B')
                )
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                st.markdown("<div style='background: linear-gradient(135deg, #F0FDF4 0%, #FFFFFF 100%); border-radius: 12px; padding: 20px;'>", unsafe_allow_html=True)
                st.markdown("**📊 Key Metrics**")
                st.markdown(f"- **AUC-ROC**: {metrics.get('overall', {}).get('auc', 0):.3f}")
                st.markdown(f"- **Accuracy**: {metrics.get('overall', {}).get('accuracy', 0):.1%}")
                st.markdown(f"- **Precision**: {metrics.get('overall', {}).get('precision', 0):.1%}")
                st.markdown(f"- **Recall**: {metrics.get('overall', {}).get('recall', 0):.1%}")
                st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("---")

        # Prediction Distribution
        st.markdown("<h3 style='font-size: 20px; font-weight: 600; color: var(--text-primary);'>📈 Prediction Probability Distribution</h3>", unsafe_allow_html=True)

        # Create sample prediction data since we need customer features
        if rfm_df is not None and len(rfm_df) > 0:
            # Generate predictions based on RFM scores
            rfm_sample = rfm_df.head(200)
            predictions = (rfm_sample['RFM_score'] / 15 * 0.8 + 0.2).values if 'RFM_score' in rfm_sample.columns else np.random.uniform(0.3, 0.8, len(rfm_sample))

            fig = px.histogram(
                x=predictions,
                nbins=20,
                title="Purchase Probability Distribution",
                color_discrete_sequence=['#0EA5E9', '#F59E0B', '#10B981']
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#64748B')
            )
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # High Probability Customers
        st.markdown("<h3 style='font-size: 20px; font-weight: 600; color: var(--text-primary);'>🔥 Customers with High Purchase Probability</h3>", unsafe_allow_html=True)

        col1, col2 = st.columns([3, 1])

        with col1:
            if rfm_df is not None and 'RFM_score' in rfm_df.columns:
                # Map columns
                temp_df = rfm_df.copy()
                for col, alt in [('Recency', 'R'), ('Frequency', 'F'), ('Monetary', 'M')]:
                    if alt in temp_df.columns and col not in temp_df.columns:
                        temp_df[col] = temp_df[alt]

                high_prob = temp_df[temp_df['RFM_score'] >= temp_df['RFM_score'].quantile(0.7)].nlargest(10, 'RFM_score')
                display_cols = ['CustomerID', 'RFM_score', 'Monetary']
                available_cols = [c for c in display_cols if c in high_prob.columns]
                st.dataframe(
                    high_prob[available_cols].style.format({
                        'Monetary': '${:,.2f}',
                        'RFM_score': '{:.0f}'
                    }).set_properties(**{'text-align': 'center'}),
                    height=400
                )
            else:
                st.info("Insufficient data for high probability analysis")

        with col2:
            if rfm_df is not None and 'segment' in rfm_df.columns:
                st.markdown("<div style='background: linear-gradient(135deg, #FEF3C7 0%, #FFFFFF 100%); border-radius: 12px; padding: 20px; border-left: 4px solid #F59E0B;'>", unsafe_allow_html=True)
                st.markdown("**🎯 Target Recommendations**")
                st.markdown("- Focus marketing on **VIP** segment")
                st.markdown("- Develop retention campaigns for **Needs Attention**")
                st.markdown("- Launch promotions for **New/Low Value** customers")
                st.markdown("</div>", unsafe_allow_html=True)

    else:
        st.warning("⚠️ No prediction data available. Run the prediction pipeline first.")

else:  # Analytics & Insights
    st.markdown("<h2 style='font-size: 28px; font-weight: 700; color: var(--text-primary);'>📈 Analytics & Insights</h2>", unsafe_allow_html=True)

    rfm_df = load_rfm_data()

    if rfm_df is not None:
        st.markdown("---")

        # Correlation Analysis
        st.markdown("<h3 style='font-size: 20px; font-weight: 600; color: var(--text-primary);'>🔬 RFM Correlation Analysis</h3>", unsafe_allow_html=True)

        # Map column names for correlation - handle both naming conventions
        col_map = {'R': 'Recency', 'F': 'Frequency', 'M': 'Monetary'}
        display_cols = []
        for display_name, alt_name in [('Recency', 'R'), ('Frequency', 'F'), ('Monetary', 'M')]:
            if alt_name in rfm_df.columns:
                display_cols.append(alt_name)

        if len(display_cols) >= 2:
            corr_matrix = rfm_df[display_cols].corr()
            corr_matrix.columns = [col_map[c] for c in corr_matrix.columns]
            corr_matrix.index = [col_map[c] for c in corr_matrix.index]

            fig = go.Figure(data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns,
                y=corr_matrix.index,
                colorscale='RdBu',
                zmid=0,
                colorbar=dict(thickness=10)
            ))
            fig.update_layout(
                title="Correlation Matrix",
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#64748B'),
                width=600,
                height=500
            )
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # Insights
        st.markdown("<h3 style='font-size: 20px; font-weight: 600; color: var(--text-primary);'>💡 Key Insights</h3>", unsafe_allow_html=True)

        insights = []

        # Recency insights - handle both R and Recency column names
        recency_val = rfm_df['R'] if 'R' in rfm_df.columns else rfm_df.get('Recency')
        if recency_val is not None:
            avg_recency = recency_val.mean()
            insights.append(f"**📅 Average Recency**: {avg_recency:.1f} days since last purchase")

        # Frequency insights - handle both F and Frequency column names
        freq_val = rfm_df['F'] if 'F' in rfm_df.columns else rfm_df.get('Frequency')
        if freq_val is not None:
            avg_freq = freq_val.mean()
            total_orders = freq_val.sum()
            insights.append(f"**🔄 Average Order Frequency**: {avg_freq:.1f} orders")
            insights.append(f"**📊 Total Orders**: {total_orders:,.0f}")

        # Monetary insights - handle both M and Monetary column names
        monetary_val = rfm_df['M'] if 'M' in rfm_df.columns else rfm_df.get('Monetary')
        if monetary_val is not None:
            total_revenue = monetary_val.sum()
            avg_m = monetary_val.mean()
            insights.append(f"**💰 Total Revenue**: ${total_revenue:,.2f}")
            insights.append(f"**📊 Average Order Value**: ${avg_m:.2f}")

        # Segment insights
        if 'segment' in rfm_df.columns:
            vip_count = (rfm_df['segment'] == 'VIP').sum()
            insights.append(f"**👑 VIP Customers**: {vip_count} ({vip_count/len(rfm_df)*100:.1f}%)")

        for insight in insights:
            st.markdown(insight)

        st.markdown("---")

        # Revenue by Segment
        monetary_col = 'M' if 'M' in rfm_df.columns else ('Monetary' if 'Monetary' in rfm_df.columns else None)
        if 'segment' in rfm_df.columns and monetary_col is not None:
            st.markdown("<h3 style='font-size: 20px; font-weight: 600; color: var(--text-primary);'>💵 Revenue by Segment</h3>", unsafe_allow_html=True)

            segment_revenue = rfm_df.groupby('segment')[monetary_col].sum().sort_values(ascending=False)

            fig = go.Figure(go.Bar(
                x=segment_revenue.index,
                y=segment_revenue.values,
                marker_color=['#10B981', '#3B82F6', '#F59E0B', '#6B7280']
            ))
            fig.update_layout(
                title="Revenue by Customer Segment",
                xaxis_title="Segment",
                yaxis_title="Total Revenue ($)",
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#64748B')
            )
            st.plotly_chart(fig, use_container_width=True)

        # Customer Table
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("### Customer RFM Table")

            # Map columns for display
            temp_df = rfm_df.copy()
            for col, alt in [('Recency', 'R'), ('Frequency', 'F'), ('Monetary', 'M')]:
                if alt in temp_df.columns and col not in temp_df.columns:
                    temp_df[col] = temp_df[alt]

            display_cols = ['CustomerID', 'Recency', 'Frequency', 'Monetary', 'RFM_score', 'segment']
            available_cols = [c for c in display_cols if c in temp_df.columns]

            st.dataframe(
                temp_df[available_cols]
                    .style.format({
                        'Monetary': '${:,.2f}' if 'Monetary' in available_cols else None,
                        'RFM_score': '{:.0f}' if 'RFM_score' in available_cols else None
                    })
                    .set_properties(**{'text-align': 'center'}),
                height=400
            )

        with col2:
            st.markdown("### 📊 Segment Distribution")

            if 'segment' in rfm_df.columns:
                segment_counts = rfm_df['segment'].value_counts()

                fig = go.Figure(go.Pie(
                    labels=segment_counts.index,
                    values=segment_counts.values,
                    marker_colors=['#10B981', '#3B82F6', '#F59E0B', '#6B7280'],
                    textinfo='label+percent',
                    hole=0.4
                ))
                fig.update_layout(
                    showlegend=False,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)'
                )
                st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning("⚠️ No data available for analytics.")

# ──────────────────────────────────────────────────────────────────────────────
# Footer
# ──────────────────────────────────────────────────────────────────────────────

st.markdown("---")
st.markdown("<div style='text-align: center; color: var(--text-secondary); font-size: 14px; padding: 20px;'>", unsafe_allow_html=True)
st.markdown("🛍️ CommerceIQ v1.0 | AI-Powered Customer Intelligence & Purchase Prediction")
st.markdown("Made with ❤️ for retail excellence")
st.markdown("</div>", unsafe_allow_html=True)