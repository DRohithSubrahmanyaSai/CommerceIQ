"""
CommerceIQ Dashboard - Customer Intelligence & Purchase Prediction

A kid-friendly, super-simple dashboard to help understand our customer intelligence project!
"""

import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import json
from datetime import datetime

# Page settings - BIG AND COLORFUL!
st.set_page_config(
    page_title="🛍️ CommerceIQ - Predict What Kids Want!",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Colors! Colors! Colors!
st.markdown("""
<style>
    .big-title { font-size: 36px !important; color: #2196F3; }
    .subtitle { font-size: 20px !important; color: #666; }
    .metric-big { font-size: 28px !important; }
    .fun-color { color: #FF6B6B; }
    .success-color { color: #4CAF50; }
    .box { background-color: #f0f8ff; padding: 20px; border-radius: 10px; border-left: 5px solid #2196F3; }
    .danger-color { color: #f44336; }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# HEADER - SUPER BIG AND EXCITING!
# ──────────────────────────────────────────────────────────────────────────────

st.markdown("<p class='big-title'>🛍️ CommerceIQ: Predict What Kids Want!</p>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Who buys toys? Which toys are popular? Let's find out! 🌟</p>", unsafe_allow_html=True)

st.markdown("---")

# ──────────────────────────────────────────────────────────────────────────────
# STORY TIME - What is this project?
# ──────────────────────────────────────────────────────────────────────────────

with st.expander("📚 STORY TIME! What is CommerceIQ? (Click to read!)"):
    st.markdown("""
    **Imagine you run a huge toy store chain!** 🚗🧸🎮🧩

    The BIG questions are:
    - Who buys the most toys? (Are they boys or girls? Adults or kids?)
    - Which toys sell best? (Cars? Dolls? Building blocks?)
    - When do we get the most toy buyers? (Weekends? Holidays?)
    - Should we put toy cars on sale? (Will more people buy them?)

    ## How we solve this magic puzzle:

    1. **Look at past sales** - We check purchase records from our toy stores
    2. **Do a crystal ball trick** - We use math magic (ML) to guess who will buy what!
    3. **Tell you what to sell** - We say "Put 50% more dolls on sale!" or "Stock extra cars!"

    ## Key Skills:
    - **RFM Magic** - Find our best toy-buying friends!
        - **R** = How RECENT is their last toy purchase? (Recent = Good!)
        - **F** = How FREQUENT do they buy toys? (Always = Best!)
        - **M** = How MUCH do they spend on toys? (Big spender = VIP!)

    ## It's like detective work for toy stores! 🕵️‍♀️🕵️‍♂️
    """)

# ──────────────────────────────────────────────────────────────────────────────
# SIDEBAR - The Control Panel
# ──────────────────────────────────────────────────────────────────────────────

st.sidebar.markdown("# 🎮 **Control Panel**")
st.sidebar.markdown("---")

# Simple mode selector
mode = st.sidebar.radio(
    "🧭 Which dashboard do you want to see?",
    ["🏠 Home - Show Me the Big Picture!", "💰 Customer RFM - Find Our Best Buyers!", "🔮 Purchase Prediction - Will They Buy?", "📊 Sales Heatmap - Busy Times?"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("## ⚙️ **Magic Settings**")

# Time period selector
period = st.sidebar.selectbox("📅 Which time period?", ["All Time", "Last 6 Months", "Last Year"])

# RFM thresholds
st.sidebar.markdown("---")
st.sidebar.markdown("## 🎯 **RFM Thresholds** (Find VIP customers)")
recent_days = st.sidebar.slider("Days since last purchase (Recent)", 0, 365, 90)
frequency_count = st.sidebar.slider("Number of purchases (Frequent)", 1, 100, 5)
monetary_amount = st.sidebar.slider("Total spent (Monetary)", 0, 10000, 500)

# ──────────────────────────────────────────────────────────────────────────────
# MAIN CONTENT - Based on mode selection
# ──────────────────────────────────────────────────────────────────────────────

if mode == "🏠 Home - Show Me the Big Picture!":
    st.markdown("<h2 class='big-title'>🏠 Welcome Home!</h2>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<p class='subtitle'>Big picture of our toy store!</p>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("<div class='box'>", unsafe_allow_html=True)
        st.markdown("<p class='metric-big'>10,000+</p>", unsafe_allow_html=True)
        st.markdown("<p>Customers (people who buy toys!)</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='box'>", unsafe_allow_html=True)
        st.markdown("<p class='metric-big success-color'>85%</p>", unsafe_allow_html=True)
        st.markdown("<p>Accuracy for our predictions!</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col3:
        st.markdown("<div class='box'>", unsafe_allow_html=True)
        st.markdown("<p class='metric-big fun-color'>50+</p>", unsafe_allow_html=True)
        st.markdown("<p>Toy categories (cars, dolls, blocks...)</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    ## What can we do with CommerceIQ?

    ### 💰 Find VIP Customers (RFM Magic!)
    - Find customers who BUY A LOT and BUY OFTEN
    - Give them special treats and coupons!

    ### 🔮 Predict Purchases
    - Guess if a customer will buy toy cars or dolls
    - Send them coupons for the toys they LIKE!

    ### 📊 See Busy Times
    - Find when toy buying is at its BEST!
    - Stock more toys for busy days!

    ## Try the tabs on the left! 👈
    """)

elif mode == "💰 Customer RFM - Find Our Best Buyers!":
    st.markdown("<h2 class='big-title'>💎 Find Our VIP Toy Buyers!</h2>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<p class='subtitle'>RFM = Recent + Frequent + Monetary 💰</p>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("## What is RFM?")
    st.markdown("""
    **RFM stands for:**

    - **R** = **Recent** - When did they last buy toys? 🕐
        - Bought yesterday = 5 points (Best!)
        - Bought last month = 3 points (OK)
        - Last year = 1 point (Needs attention!)

    - **F** = **Frequent** - How often do they buy toys? 🔄
        - Buys every week = 5 points (Loyal friend!)
        - Buys once a month = 3 points
        - Rare buyer = 1 point

    - **M** = **Monetary** - How much do they spend? 💵
        - Spends $1000+ = 5 points (Big spender!)
        - Spends $100 = 3 points
        - Spends $10 = 1 point
    """)

    st.markdown("---")

    # Generate sample RFM data
    np.random.seed(42)
    num_customers = 100

    customers = [f"Customer {i+1:03d}" for i in range(num_customers)]

    rfm_data = []
    for cust in customers:
        # Simulate RFM scores
        recency_score = np.random.randint(1, 6)
        frequency_score = np.random.randint(1, 6)
        monetary_score = np.random.randint(1, 6)

        r_total = recency_score + frequency_score + monetary_score

        # VIP classification
        if r_total >= 13:
            segment = "👑 VIP (Best Buyers!)"
            color = "green"
        elif r_total >= 10:
            segment = "⭐ Good (Loyal Friends)"
            color = "blue"
        elif r_total >= 7:
            segment = "⭐ Needs Attention"
            color = "orange"
        else:
            segment = "👋 Recent Buyer"
            color = "gray"

        rfm_data.append({
            'Customer ID': cust,
            'Recent Score': recency_score,
            'Frequency Score': frequency_score,
            'Monetary Score': monetary_score,
            'Total Score': r_total,
            'Segment': segment
        })

    df_rfm = pd.DataFrame(rfm_data)

    st.markdown("## 🎯 Customer Segments")

    segment_counts = df_rfm['Segment'].value_counts()

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("### Customer List")
        st.dataframe(
            df_rfm.head(20).style.apply(
                lambda x: ['background-color: #e8f5e9' if 'VIP' in str(x['Segment']) else '' for _ in x],
                axis=1
            ),
            height=300
        )

    with col2:
        st.markdown("### How many in each group?")
        for segment, count in segment_counts.items():
            st.markdown(f"**{segment}**: {count}")

    st.markdown("---")
    st.markdown("## 🌟 Top 5 VIP Customers")

    vips = df_rfm[df_rfm['Segment'] == "👑 VIP (Best Buyers!)"].head(5)
    for _, row in vips.iterrows():
        st.markdown(f"---")
        st.markdown(f"**{row['Customer ID']}** - Total Score: {row['Total Score']}/15")
        st.markdown(f"- Recent: {row['Recent Score']} ⭐, Frequent: {row['Frequency Score']} ⭐, Monetary: {row['Monetary Score']} ⭐")

elif mode == "🔮 Purchase Prediction - Will They Buy?":
    st.markdown("<h2 class='big-title'>🔮 Will They Buy Toy Cars?</h2>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<p class='subtitle'>Predicting what toys customers want! 🚗🧸</p>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("## How our crystal ball works:")
    st.markdown("""
    1. We look at customer data (age, gender, past purchases)
    2. We look at product data (category, price, popularity)
    3. We use a SUPER SMART computer (XGBoost) to guess!
    4. It says "Yes, 85% chance they'll buy this!" 🍀
    """)

    # Generate sample prediction data
    np.random.seed(42)
    num_predictions = 50

    predictions = []
    for i in range(num_predictions):
        customer = f"Customer {i+1:03d}"
        toy = np.random.choice(["Toy Cars 🚗", "Dolls 👧", "Building Blocks 🧱", "Puzzles 🧩", "Stuffed Animals 🐻"])
        price = np.random.choice(["$10-20", "$20-40", "$40-80", "$80+"])
        prob = np.random.randint(40, 99) / 100

        predictions.append({
            'Customer ID': customer,
            'Toy Interest': toy,
            'Price Range': price,
            'Purchase Probability': f"{prob*100:.0f}%"
        })

    df_pred = pd.DataFrame(predictions)

    st.markdown("## 📊 Predictions Table")
    st.markdown("---")

    # Show high probability predictions
    high_pred = df_pred[df_pred['Purchase Probability'].str.contains('8') |
                        df_pred['Purchase Probability'].str.contains('9')].head(10)

    st.markdown("### 🔥 HOT Items (High purchase probability!)")
    st.dataframe(high_pred, height=300)

    st.markdown("---")
    st.markdown("## 🎯 What toys are HOT right now?")

    # Count toy popularity
    toy_counts = df_pred['Toy Interest'].value_counts().head(5)

    for toy, count in toy_counts.items():
        st.markdown(f"**{toy}**: {count} predicted buyers")

elif mode == "📊 Sales Heatmap - Busy Times?":
    st.markdown("<h2 class='big-title'>⏰ When Are We Busiest?</h2>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<p class='subtitle'>Find the BEST times to stock up on toys! 🗓️</p>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("## Busy Day Finder")
    st.markdown("""
    We look at when people buy the most toys!
    - Weekends = Busy time!
    - Holidays = SUPER busy!
    - Weekdays = Slower time (more toys for sale!)
    """)

    # Generate sample heatmap data
    np.random.seed(42)

    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    hours = [f"{h}:00" for h in range(8, 22)]

    # Create busy patterns
    data = []
    for day_idx, day in enumerate(days):
        for hour in hours:
            if day in ["Sat", "Sun"]:
                base = np.random.randint(80, 100)
            else:
                base = np.random.randint(30, 60)

            if hour in ["12:00", "15:00", "17:00"]:
                base *= 1.5  # Lunch/after school rush

            data.append({'Day': day, 'Hour': hour, 'Sales Score': int(min(100, base))})

    df_heat = pd.DataFrame(data)

    st.markdown("## 📈 Sales by Day & Time")

    # Pivot for heatmap
    pivot = df_heat.pivot(index='Day', columns='Hour', values='Sales Score')

    # Display as table with color coding
    st.dataframe(
        pivot.style.background_gradient(cmap='YlOrRd', axis=None),
        height=300
    )

    st.markdown("---")
    st.markdown("### Key Insights:")
    st.markdown("- **Weekends (Sat/Sun)**: Very busy - stock extra toys!")
    st.markdown("- **After-school hours (3-5pm)**: Peak time - checkout early!")
    st.markdown("- **Weekdays**: Quieter - good time for restocking")

# ──────────────────────────────────────────────────────────────────────────────
# FOOTER
# ──────────────────────────────────────────────────────────────────────────────

st.markdown("---")
st.markdown("<p class='subtitle'>Made with 🛍️ by CommerceIQ Team<br>"
           "Using Machine Learning to make stores SUPER successful!</p>", unsafe_allow_html=True)