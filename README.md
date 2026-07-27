[FinVaultPro_README.md](https://github.com/user-attachments/files/30432485/FinVaultPro_README.md)[Uplo<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0F2E29,50:1B4B43,100:23695D&height=180&section=header&text=FinVault%20Pro&fontSize=42&fontColor=E8C468&fontAlignY=42&desc=Advanced%20Financial%20Systems%20Ecosystem&descAlignY=62&descColor=D8E8E3" width="100%"/>

<img src="https://img.shields.io/badge/Python-1B4B43?style=for-the-badge&logo=python&logoColor=E8C468" />
<img src="https://img.shields.io/badge/Tkinter-1B4B43?style=for-the-badge&logo=python&logoColor=E8C468" />
<img src="https://img.shields.io/badge/Oracle_21c_XE-1B4B43?style=for-the-badge&logo=oracle&logoColor=E8C468" />
<img src="https://img.shields.io/badge/ReportLab-1B4B43?style=for-the-badge&logo=adobeacrobatreader&logoColor=E8C468" />

</div>

## 📈 Overview

**FinVault Pro** is a 13-tab desktop trading and personal-finance platform built to bridge software engineering with applied quantitative finance. It combines portfolio tracking, options pricing, technical analysis, and automated reporting into a single Oracle-backed desktop application.

## ✨ Key Features

| Module | Description |
|---|---|
| 💰 **Financial Scoring Engine** | 9-rule recommendation engine that scores a user's overall financial health |
| 📊 **Options Pricing** | Black-Scholes model implementation for options valuation |
| 📉 **Technical Indicators** | RSI, MACD, and Bollinger Bands, with candlestick and chart-pattern visualizations |
| 📄 **Automated Reporting** | ReportLab-generated PDF financial reports |
| 🔐 **Security** | SHA-256 password hashing with input validation across all modules |
| 🎓 **Certification Quiz** | Built-in finance quiz module with auto-generated PDF certificates |
| 💼 **Portfolio Tracker** | Full holdings and expense tracking system |

## 🏗️ Tech Stack

- **Language:** Python
- **UI:** Tkinter (desktop GUI)
- **Database:** Oracle 21c XE (`oracledb`, thin mode)
- **Reporting:** ReportLab
- **Security:** SHA-256 hashing, validated input pipelines

## 🗂️ Architecture Notes

- Schema: `C##PROJECT_USER`, DSN `localhost:1521/XE` (or `XEPDB1`)
- Bind variables use tuple format (required by `oracledb`, not integer-keyed dicts)
- Three additional Oracle tables added in v2.0.1 to support the scoring and recommendation engine

## 🚀 Getting Started

```bash
# Clone the repository
git clone https://github.com/dattatreya-07/FinVaultPro.git
cd FinVaultPro

# Install dependencies
pip install -r requirements.txt

# Configure Oracle DSN in config file, then run
python main.py
```

## 📌 Roadmap

- [ ] Web-based companion dashboard
- [ ] Live market data feed integration
- [ ] Export to Excel alongside PDF reports

---

<div align="center">
<sub>Built by <a href="https://www.linkedin.com/in/dattatreya-mk">Dattatreya M K</a> — Aspiring Fintech Analyst</sub>
</div>
ading FinVaultPro_README.md…]()

# FinVault Pro — Setup & Run Guide

## Prerequisites
- Python 3.10+
- Oracle Database 21c XE (local)
- pip

## Step 1: Install Dependencies
```
pip install -r requirements.txt
```

## Step 2: Configure Database
Edit `database.py` lines 8–10:
```python
DB_USER     = "your_oracle_username"
DB_PASSWORD = "your_oracle_password"
DB_DSN      = "localhost:1521/XEPDB1"   # or your service name
```

## Step 3: Run SQL Setup
In SQL*Plus or Oracle SQL Developer, run:
```
@schema_and_data.sql
```
This creates the 4 new tables and inserts 10 rows per table.

## Step 4: Fix Sample User Passwords (run once)
Edit `fix_users.py` with your DB credentials, then:
```
python fix_users.py
```
All 10 sample users will have password: **Pass@1234**

| Email | Password |
|---|---|
| arjun@mail.com | Pass@1234 |
| priya@mail.com | Pass@1234 |
| ravi@mail.com  | Pass@1234 |
| (any sample email) | Pass@1234 |

## Step 5: Launch Application
```
python main.py
```

## Project Structure
```
finvault/
├── main.py                  ← Entry point
├── database.py              ← Oracle connection + all queries
├── requirements.txt
├── schema_and_data.sql      ← New tables + 10 INSERT rows per table
├── BUSINESS_RULES.md
│
├── ui/
│   ├── theme.py             ← Dark/Light theme + widget helpers
│   ├── auth.py              ← Login / Register
│   ├── budget.py            ← Income & Expense module
│   ├── trading.py           ← Charts, Search, Options, Strategies
│   ├── health.py            ← Score, Recommendations, Goals, PDF
│   └── education.py         ← Learn + Quiz
│
├── analytics/
│   ├── charts.py            ← Bar, pie, trend charts + CAGR/XIRR
│   └── indicators.py        ← RSI, MACD, Bollinger, Candlestick chart
│
├── options/
│   └── black_scholes.py     ← Black-Scholes pricing + all 5 Greeks
│
├── strategies/
│   └── payoff.py            ← 10 options strategies + payoff diagrams
│
├── utils/
│   ├── engine.py            ← Health score + recommendation engine
│   └── file_io.py           ← CSV import/export
│
└── reports/
    └── pdf_report.py        ← ReportLab PDF generator
```

## Modules Overview
| Module        | Features |
|---------------|----------|
| Education     | 5 topics: MFs, Stocks, Options, Bonds, Personal Finance + quiz |
| Budget        | Income CRUD, Expense entry, bar/pie/trend charts |
| Trading       | Candlestick+indicator chart, Search engine, Options Greeks, 10 Strategy payoffs, Candlestick & Chart pattern library |
| Health        | 4-component score (0–100), 5 recommendations, Goal planner, Portfolio charts, PDF report |
"# FinVault" 
"# FinVault" 
