# 🛍️ CommerceIQ - Retail Customer Intelligence Project

> **What this project does**: Helps stores understand their customers and make money!

## 🎯 In Simple Words

Imagine you run a store. You want to know:
- Who are your best customers?
- Why do some people stop shopping with you?
- How can you make more money?

This project is like having a **super-powered detective** that:
1. **Finds your favorite customers** (the ones who buy the most)
2. **Saves customers you might lose** (before they go to another store)
3. **Helps you sell more stuff** (so you make more money!)

---

## 👶 Think Of It Like This

**You have a lemonade stand** 🍋

| What happens | What CommerceIQ does |
|--------------|---------------------|
| Kids buy lemonade every day | We notice who are regular friends |
| Some kids come once, then stop | We say "Hey, this friend might not come back!" |
| Some kids buy the most | We call them "VIP Friends" |
| You want to know when to give special deals | We help you give the right deal at the right time |

---

## 📊 What We Actually Build

### Part 1: Customer Detective 📋
We look at customer data and find:
- **RFM Score** = How good is each customer?
  - **R** = Recency (How recently did they buy?)
  - **F** = Frequency (How often do they buy?)
  - **M** = Monetary (How much do they spend?)

🎯 **Customer Types**:
- 🌟 VIP - Buy lots, all the time!
- ❤️ Good - Your regular friends
- 😢 Needs Attention - Haven't bought recently, might leave
- 👋 New/Low Value - Just started or don't buy much

### Part 2: Purchase Predictor 🤖
We predict: **"Will this customer buy something in the next 90 days?"**

We use **XGBoost** (Smart Detective AI) to make predictions:
- Looks at customer history
- Finds patterns in what they buy
- Guesses who will buy next

### Part 3: Profit Dashboard 💰
A colorful page that shows:
- How much money each customer brings
- Which products are most popular
- Who to talk to about deals

---

## 🚀 Quick Demo Steps

1. **Run the dashboard**: `streamlit run dashboard/app.py`
2. **Try RFM analysis**: `python -c "from src.rfm_engine import *; run_pipeline()"`
3. **Try predictions**: `python -c "from src.prediction_engine import *; run_pipeline()"`

---

## 📦 Tech Tools Used

| Kid Explanation | Real Tech Name |
|-----------------|----------------|
| Computer Detective | Python |
| Big Notebook | Excel file |
| Super Organizer | PostgreSQL database |
| Math Wizards | dbt (data build tool) |
| Smart Guesser | XGBoost + Machine Learning |
| Pretty Charts | Streamlit Dashboard |

---

## 🎓 Learning Targets (What You Can Build From This)

After studying this project, you'll understand:
- How stores keep track of millions of customers
- How to predict if someone will buy
- How to use math to grow a business
- How to build dashboards (like fancy charts)

---

## 📈 Project Files Explained

```
📁 CommerceIQ-Retail-Customer-Intelligence
│
├── 📖 README.md ← THIS FILE - Your guide!
│
├── 📁 src/           ← Python programs
│   ├── data_prep.py     ← Loads and prepares data 📥
│   ├── rfm_engine.py    ← Finds VIP customers 🕵️
│   └── prediction_engine.py ← Predicts purchases 🔮
│
├── 📁 sql/           ← Database questions
│   ├── inter/         ← Smart analysis questions
│   │   ├── orders_raw.sql
│   │   └── customers_raw.sql
│   │
│   ├── marts/         ← Money-making insights
│   │   ├── rfm_summary.sql
│   │   └── customer_purchases.sql
│   │
│   ├── dbt_project.yml
│   └── README.md
│
├── 📁 dashboard/     ← Pretty charts for your boss
│   └── app.py         ← Kid-friendly Streamlit dashboard
│
├── 📁 models/        ← Saved AI models
├── 📁 tests/         ← Safety checks
│   └── test_commerceiq.py
│
├── 📁 docs/          ← More grown-up explanations
├── 📁 data/          ← Where data lives
├── 📁 reports/       ← Output files
└── requirements.txt  ← Tools we need
```

---

## 📊 Test Results (All Should Pass! ✅)

```bash
pytest tests/test_commerceiq.py -v

✅ RFM pipeline runs successfully
✅ R score range [1-5]
✅ F score range [1-5]
✅ M score range [1-5]
✅ Total RFM range [3-15]
✅ Recency non-negative (no leakage)
✅ Segment labels exist
✅ Prediction AUC is valid
✅ Predictions are valid probabilities
```

---

## 📖 Data We Use

- **Name**: UCI Online Retail II
- **What**: 1 million shopping trips from a UK store
- **When**: January 2010 to December 2011
- **Fun Fact**: This is pretend data - not real customer names!

---

## 🤝 Questions To Ask Yourself

1. If you saw a customer who hasn't visited in 2 months, what would you do?
2. How could you make that customer spend more money?
3. What would happen if you gave them a free cookie?

---

## 👨‍💻 For Students

**Run these commands to try it yourself:**
```bash
# Install tools
pip install -r requirements.txt

# Test if everything works
pytest tests/test_commerceiq.py -v

# Run the dashboard
streamlit run dashboard/app.py
```

---

## 🏷️ Tags for Job Apps

`#Python` `#MachineLearning` `#DataAnalysis` `#Retail` `#CustomerAnalytics` `#RFMSegmentation` `#PredictionModels` `#Streamlit` `#SQL` `#dbt` `#XGBoost`

---

> **Author**: Claude Code - Your AI Coding Assistant  
> **Made for**: Data Analytics Portfolio Project

---

## 🔥 Key Insight

> The magic formula for customer success = **Know your customers + Predict their needs + Give them something special**

This project teaches you how businesses do exactly that with computer science!