# FinVault Pro — Business Rules Document
# Version 2.0 | Fully Offline | Oracle 21c Backend

---

## MODULE 1: AUTHENTICATION

BR-AUTH-01  Each user must have a unique email address (enforced by DB UNIQUE constraint).
BR-AUTH-02  Passwords are hashed using SHA-256 before storage. Plain-text passwords are never stored.
BR-AUTH-03  Password must be at least 6 characters. Validated client-side before DB insert.
BR-AUTH-04  Login requires exact match on email + hashed password.
BR-AUTH-05  User ID is system-generated using MAX(user_id)+1 pattern.
BR-AUTH-06  Date of Birth must be in YYYY-MM-DD format. Validated before insert.

---

## MODULE 2: INCOME

BR-INC-01   Source field is mandatory; cannot be empty.
BR-INC-02   Amount must be a positive numeric value.
BR-INC-03   Income date defaults to today if not provided.
BR-INC-04   Income type must be one of: Salary, Business, Passive, Other.
BR-INC-05   Each income record is linked to a user via user_id foreign key.
BR-INC-06   Deletion of an income record is permanent and irreversible.
BR-INC-07   Monthly income summary groups records by YYYY-MM for trend analysis.

---

## MODULE 3: EXPENSES

BR-EXP-01   Each user has at most ONE expense record (upsert pattern: update if exists, else insert).
BR-EXP-02   All expense fields default to 0 if not provided.
BR-EXP-03   Total expense = HRA + DA + Utilities + Insurance + Entertainment + Extra Expense.
BR-EXP-04   Insurance field is used to determine insurance presence for recommendation engine.
BR-EXP-05   Expense values must be non-negative numeric values.

---

## MODULE 4: INVESTMENTS

BR-INV-01   Investment amount must be greater than 0.
BR-INV-02   Instrument type must be one of: STOCK, MF, FD, BOND, COMMODITY.
BR-INV-03   Instrument ID must reference a valid record in the corresponding instrument table.
BR-INV-04   Current value must be updated periodically to reflect gain/loss accurately.
BR-INV-05   Status must be: Active, Closed, or Pending.
BR-INV-06   Investment date must be a valid date in YYYY-MM-DD format.
BR-INV-07   Portfolio allocation pie chart shows distribution of current value by instrument type.

---

## MODULE 5: PORTFOLIO

BR-POR-01   Each portfolio belongs to one user.
BR-POR-02   Asset split percentages for a portfolio should sum to 100 (validated in UI).
BR-POR-03   Portfolio total_value is the sum of all associated investment current_values.
BR-POR-04   Asset types in PORTFOLIO_ASSET_SPLIT: STOCK, MF, BOND, FD, COMMODITY, GOLD, CASH.

---

## MODULE 6: GOALS

BR-GOL-01   Goal amount must be a positive numeric value.
BR-GOL-02   Duration must be a positive integer (in months).
BR-GOL-03   Saved type must be one of: SIP, RD, FD, MF, Other.
BR-GOL-04   Expected return must be a positive percentage (e.g., 12 = 12% p.a.).
BR-GOL-05   Monthly SIP is calculated using the standard SIP formula:
            SIP = FV × r / [(1+r)^n - 1], where r = monthly rate, n = months.
BR-GOL-06   Daily and weekly savings are derived from monthly SIP (÷30 and ÷4.33).
BR-GOL-07   Lumpsum equivalent uses present value discounting formula.

---

## MODULE 7: TRANSACTIONS

BR-TXN-01   Transaction type must be: BUY, SELL, DIVIDEND, TRANSFER.
BR-TXN-02   Quantity must be a positive integer.
BR-TXN-03   Price must be a positive numeric value.
BR-TXN-04   Transaction date must be a valid date in YYYY-MM-DD format.
BR-TXN-05   Broker name is optional but recommended for tracking.

---

## MODULE 8: FINANCIAL HEALTH SCORE

BR-SCO-01   Score is computed out of 100 with the following weights:
            - Savings Rate    → 30 pts (full score if savings rate ≥ 30%)
            - Investment ROI  → 25 pts (full score if ROI ≥ 50%)
            - Diversification → 20 pts (4 pts per unique asset type, max 5 types)
            - Expense Control → 25 pts:
                Expense ratio < 50%  → 25 pts
                50–70%               → 15 pts
                70–90%               → 8 pts
                > 90%                → 2 pts
BR-SCO-02   Score is not stored automatically; it is computed on-demand.
BR-SCO-03   Score labels: ≥80 = Excellent, ≥60 = Good, ≥40 = Average, <40 = Needs Work.
BR-SCO-04   Score can optionally be persisted to FINANCIAL_SCORE table for history.

---

## MODULE 9: RECOMMENDATION ENGINE

BR-REC-01   Recommendations are rule-based; no AI/ML or external API is used.
BR-REC-02   Top 5 recommendations are shown, sorted by priority.
BR-REC-03   Recommendation triggers:
            - Emergency fund is always recommended (Priority 1)
            - No insurance on record → Term + Health insurance (Priority 2)
            - Savings rate < 20% → Increase savings (Priority 3)
            - Fewer than 3 asset types → Diversify (Priority 4)
            - Invested < 3× monthly income → Start SIP (Priority 5)
            - No COMMODITY investment → Add Gold (Priority 6)
            - Always warn about risky instruments (Priority 7)
BR-REC-04   Suggested SIP amount = 30% of net savings, rounded to nearest ₹500.
BR-REC-05   Minimum suggested SIP = ₹500/month.

---

## MODULE 10: INVESTMENT SUGGESTION ENGINE

BR-SUG-01   Suggestions are rule-based; no external data feeds required.
BR-SUG-02   Allocation for suggested investments:
            - 40% → Nifty 50 ETF (Low risk, index)
            - 30% → Flexi Cap Mutual Fund (Medium risk, wealth creation)
            - 10% → Digital Gold / Gold ETF (Hedge)
            - 20% → Liquid/Short Duration MF (Stability)
BR-SUG-03   The following instruments are explicitly avoided in suggestions:
            - Intraday trading
            - Margin Trading Facility (MTF)
            - F&O without hedging
            - Penny stocks
            - Sectoral/thematic funds (for beginners)

---

## MODULE 11: TECHNICAL ANALYSIS (CHARTS)

BR-TEC-01   OHLC data is simulated locally using a normal distribution random walk.
BR-TEC-02   Seed price is taken from STOCK.unit_price for realism.
BR-TEC-03   EMA periods supported: 9, 20, 50.
BR-TEC-04   RSI period: 14 (standard). Overbought ≥ 70, Oversold ≤ 30.
BR-TEC-05   MACD uses: Fast=12, Slow=26, Signal=9 (standard settings).
BR-TEC-06   Bollinger Bands: 20-period SMA ± 2 standard deviations.
BR-TEC-07   All charts use matplotlib with TkAgg backend (offline, no internet).
BR-TEC-08   Candlestick body color: Green = Close ≥ Open, Red = Close < Open.

---

## MODULE 12: OPTIONS MODULE

BR-OPT-01   Black-Scholes model is used for European-style option pricing.
BR-OPT-02   All 5 Greeks are computed: Delta, Gamma, Theta, Vega, Rho.
BR-OPT-03   Input validation: T > 0 and σ > 0 required; returns zeros otherwise.
BR-OPT-04   Theta is expressed in daily terms (÷365).
BR-OPT-05   Vega and Rho are expressed per 1% change (÷100).
BR-OPT-06   Risk-free rate default: 7% (RBI repo rate approximation).
BR-OPT-07   Volatility input: 0–1 scale (e.g., 0.25 = 25% annualized IV).

---

## MODULE 13: OPTIONS STRATEGIES

BR-STR-01   10 strategies are implemented: Long Call, Long Put, Covered Call,
            Protective Put, Bull Call Spread, Bear Put Spread, Long Straddle,
            Long Strangle, Butterfly, Iron Condor.
BR-STR-02   Payoff diagrams plot profit/loss at expiry across a range of spot prices.
BR-STR-03   Green shading = profit zone, Red shading = loss zone.
BR-STR-04   Strike and Spot price are marked on the payoff chart.
BR-STR-05   All strategy descriptions are stored in-memory (no DB required).

---

## MODULE 14: EDUCATION & QUIZ

BR-EDU-01   Education topics are stored in-app (no DB table required).
BR-EDU-02   Topics covered: Mutual Funds, Stocks, Options Basics, Bonds, Personal Finance.
BR-EDU-03   Each topic includes a 3-question multiple-choice quiz.
BR-EDU-04   Quiz score is tracked per session (not persisted to DB).
BR-EDU-05   Quiz results are shown immediately after submission.
BR-EDU-06   Topics are navigable via a sidebar list.

---

## MODULE 15: PDF REPORT

BR-PDF-01   PDF is generated using reportlab; no external API or internet required.
BR-PDF-02   Report includes: User profile, Health score, Financial summary,
            Portfolio table, Goals table, Top 5 recommendations.
BR-PDF-03   Default save location: ~/Documents/FinVault_Report_{user_id}_{timestamp}.pdf
BR-PDF-04   User can override save path via file dialog.
BR-PDF-05   Report is A4 size with 2cm margins.

---

## MODULE 16: FILE I/O

BR-FIO-01   CSV export is supported for Income and Investment records.
BR-FIO-02   CSV import is supported for Income records.
BR-FIO-03   Imported records are validated before DB insert; invalid rows are skipped.
BR-FIO-04   File paths are selected via native OS file dialogs.

---

## MODULE 17: UI / UX

BR-UI-01    Application starts with a Title Card screen (4 pillars shown).
BR-UI-02    Login/Register is via a modal window before main app loads.
BR-UI-03    Main navigation uses a collapsible sidebar with icon+label buttons.
BR-UI-04    Dark mode is the default theme; Light mode is available via toggle.
BR-UI-05    Theme change re-renders the entire main app for consistency.
BR-UI-06    All forms validate inputs and show messagebox errors on failure.
BR-UI-07    Scrollable frames are used where content may exceed visible area.
BR-UI-08    Treeview tables support row selection for delete/detail operations.

---

## MODULE 18: DATABASE

BR-DB-01    oracledb thin mode is used (no Oracle Client installation required).
BR-DB-02    Connection parameters (user/password/DSN) are in database.py.
BR-DB-03    All queries use named/positional bind variables to prevent SQL injection.
BR-DB-04    Connections are opened and closed per query (no persistent pool).
BR-DB-05    Primary keys use MAX(id)+1 pattern (suitable for single-user desktop app).
BR-DB-06    All DB errors are caught and surfaced via messagebox to the user.
BR-DB-07    Dates are inserted using TO_DATE with 'YYYY-MM-DD' format mask.

---

## GENERAL CONSTRAINTS

GC-01   The application is fully offline. No internet connectivity is required.
GC-02   No external financial APIs are used (no NSE, BSE, Yahoo Finance, etc.).
GC-03   All market data (stocks, MFs, bonds) is sourced from the local Oracle DB.
GC-04   OHLC data for charts is simulated locally using a random walk algorithm.
GC-05   The application targets Windows with Python 3.10+ and Oracle 21c XE.
GC-06   Tkinter is the sole GUI framework; no third-party GUI libraries are used.
GC-07   Matplotlib uses TkAgg backend exclusively for embedded chart rendering.
