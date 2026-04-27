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
