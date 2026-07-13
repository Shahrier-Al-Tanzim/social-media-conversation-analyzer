# TakaPay Social Media Conversation Analyzer 📊

A premium, interactive Streamlit dashboard designed to turn messy, multilingual (Bangla + English + Banglish) social media chatter about **TakaPay** into actionable business intelligence.

---

## 🛠️ What Was Built

We built a modular, production-ready sentiment analysis engine and interactive dashboard system:
- **Backend Data Engine (`analyzer.py`):** Handles CSV loading, structures timestamps, extracts competitor mentions (`NgoodPay`), and runs a keyword heuristic model to correct wrong sentiment labels.
- **Frontend Dashboard (`app.py`):** A high-end Streamlit web interface with a dark-mode theme, glassmorphic metric cards, filtering controls (by platform, topic, corrected sentiment, and keywords), interactive graphs (via Plotly), and an raw conversation explorer.

---

## 💡 Product Insight & Decisions

### 1. Data Cleaning & Sentiment Correction (Core Callout)
Social media feeds are inherently noisy. During inspection, we noticed that **7.88% of the records are heavily mislabeled**.
* *Example:* A user complaining that a 2,000 BDT transaction is pending for 4 days is originally labeled **Positive** with a score of `93`. 
* *Our Decision:* We developed a backend correction layer. Using localized Bangla/English negative indicators (e.g. `কেটে নিয়েছে`, `হয়নি`, `dhorlo na`, `pending`, `fail`, `robbery`) and positive indicators (e.g. `smooth`, `solved`, `cashback`, `darun`), we flag and correct these discrepancies.
* *Value to Brand Managers:* Prevents artificial inflation of satisfaction scores, exposing real operational issues (e.g., failed transactions).

### 2. Competitor Battleground (TakaPay vs. NgoodPay)
We found 81 direct comparisons with **NgoodPay**. 
* *Insight:* Users consistently reference NgoodPay for lower cash-out fees, better customer support, and extra bonuses.
* *Value to Brand Managers:* Helps product team identify where they are losing market share and prioritize feature adjustments (e.g., revising withdrawal charges).

---

## 🚧 If We Had Another Week...

1. **Transformer-Based Multilingual NLP (e.g., BanglaBERT):** Implement a deep-learning sequence classification model to handle complex semantics, sarcasm, and slang instead of heuristic keyword filters.
2. **Alert Trigger System:** Push instant Slack or email notifications when negative engagement on a specific topic (e.g. `failed_transaction`) spikes.
3. **Word Cloud & N-gram Analysis:** Provide text-based analysis showing visual clusters of trending complaints or feature requests.

---

## 🤖 Where AI Helped vs. Overrode

* **AI Help:** Fast prototyping of CSS layout configurations and Streamlit interface skeleton structures.
* **Overrides:** The initial naive prompts assumed sentiment scores could be trusted. We noticed extreme mismatches in the Bangla and Banglish texts (e.g., transaction failure labeled as positive). We overrode standard model suggestions and created custom heuristic maps specifically matching region-specific terms.

---

## 🚀 How to Run Locally

### Prerequisites
- Python 3.10+ installed.

### Setup and Start
1. Clone the repository and navigate into it:
   ```bash
   cd social-media-conversation-analyzer
   ```
2. Create and activate virtual environment:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install pandas streamlit matplotlib plotly
   ```
4. Run the application:
   ```bash
   streamlit run app.py
   ```
5. Run tests:
   ```bash
   python test_analyzer.py
   ```
