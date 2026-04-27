# FinVault Pro — Module & Strategy Definitions Reference

> **Purpose:** This file documents every module and file in FinVault Pro — what it does,
> which key techniques and strategies it uses, and how the pieces connect.

---

## Table of Contents

1. [main.py](#1-mainpy)
2. [database.py](#2-databasepy)
3. [ui/theme.py](#3-uithemepy)
4. [ui/auth.py](#4-uiauthpy)
5. [ui/budget.py](#5-uibudgetpy)
6. [ui/health.py](#6-uihealthpy)
7. [ui/trading.py](#7-uitradingpy)
8. [ui/education.py](#8-uieducationpy)
9. [analytics/charts.py](#9-analyticschartspy)
10. [analytics/indicators.py](#10-analyticsindicatorspy)
11. [utils/engine.py](#11-utilsenginepy)
12. [utils/file_io.py](#12-utilsfile_iopy)
13. [options/black_scholes.py](#13-optionsblack_scholespy)
14. [strategies/payoff.py](#14-strategiespayoffpy)
15. [reports/pdf_report.py](#15-reportspdf_reportpy)
16. [How Expense & Savings Are Calculated](#16-how-expense--savings-are-calculated)

---

## 1. `main.py`

**Role:** Application entry point and top-level navigation shell.

### Classes

| Class | Purpose |
|---|---|
| `TitleScreen` | Splash/welcome screen shown on first launch |
| `MainApp` | Sidebar navigation host after login |
| `FinVaultApp` | Root orchestrator — creates the Tk window, manages theme |

### Key Techniques

- **Frame-swap navigation:** `_switch()` destroys all children of `content_area` and instantiates a fresh screen class. This avoids stale widget references and ensures the theme is always re-read from `theme.get()` at construction time.
- **Theme toggle via rebuild:** `_toggle_theme()` calls `theme.apply()` then destroys and recreates the `MainApp` frame — guaranteeing every ttk style and tk colour is refreshed without complex propagation.
- **Event-based sign-out:** A virtual event `<<SignOut>>` is fired on the root window; `FinVaultApp` listens and routes back to the title screen, keeping `MainApp` decoupled from the auth flow.
- **Lazy screen imports:** Each UI module (`budget`, `trading`, etc.) is imported inside `_switch()` — not at the top of the file — so startup time is fast and circular imports are avoided.

---

## 2. `database.py`

**Role:** Single source of truth for all Oracle DB interactions. All SQL lives here; no other module writes raw SQL.

### Connection Strategy

- **oracledb thin mode** — no Oracle client installation needed.
- Connection string: `localhost:1521/XE` (service name configurable at top of file).
- Every function opens a fresh connection and closes it in a `finally` block — simple and safe for a desktop app with low concurrency.

### Generic Helper `_exec(sql, params, fetch)`

Centralises cursor lifecycle, column-name mapping (lowercased), and result shaping:
- `fetch="all"` → list of dicts
- `fetch="one"` → single dict or `None`
- `fetch="none"` → commits and returns rowcount

### Key Techniques

| Technique | Where Used |
|---|---|
| **Positional bind variables** (`:1, :2 …`) | All DML — prevents SQL injection, required by oracledb thin |
| **`NVL(expr, 0)`** | All aggregate queries — avoids NULL propagating to Python |
| **`TO_DATE(:n,'YYYY-MM-DD')`** | Date inserts — portable across Oracle locales |
| **`_next_id(cur, table, pk_col)`** | Manual PK generation via `MAX(pk)+1` — no sequences needed |
| **`ORA-00942` guard** | `EXPENSE_ENTRIES` functions catch table-not-found and auto-create the table or return empty, so the app works on DBs that haven't re-run setup SQL |
| **`_ensure_expense_entries_table()`** | DDL inside PL/SQL `BEGIN … EXCEPTION WHEN OTHERS`; uses `SQLCODE != -955` to ignore "already exists" |

### Expense Calculation (critical — see §16)

| Function | What It Sums |
|---|---|
| `get_total_expense_categories(user_id)` | Fixed monthly fields: HRA + DA + Utilities + Insurance + Entertainment + Extra from the `EXPENSES` table |
| `get_total_expense_entries(user_id)` | All individual dated rows in `EXPENSE_ENTRIES` |
| `get_total_expense(user_id)` | **Both combined** — the single correct total for savings-rate and health-score calculations |

### Income Calculation

- `get_total_income(user_id)` — `SUM(amount)` across all rows in the `INCOME` table for the user.
- `get_monthly_income_summary(user_id)` — Groups by `YYYY-MM` for the monthly trend chart.
- `get_monthly_expense_summary(user_id)` — Same grouping but from `EXPENSE_ENTRIES` (dated entries only).

---

## 3. `ui/theme.py`

**Role:** Global design system — colour tokens, ttk styles, and reusable widget factories.

### Technique: Centralised Token Dictionary

Two palette dicts (`DARK`, `LIGHT`) each define 16 semantic colour keys (e.g. `accent`, `card`, `muted`). All UI code reads `theme.get()` — never hard-codes hex values — so switching theme requires only changing `_current`.

### `apply(root, is_dark)`

Configures all ttk styles in one call using `"clam"` as the base theme (most customisable). Styles defined:

| Style | Usage |
|---|---|
| `Accent.TButton` | Primary action buttons |
| `Success.TButton` | Add/Save confirmations (green) |
| `Danger.TButton` | Delete actions (red) |
| `Treeview` / `Treeview.Heading` | All data tables |
| `TNotebook.Tab` | Tab bars across all screens |

### Widget Factories

- `stat_card(parent, title, value, color)` — Returns a themed card Frame with two Labels; used everywhere for KPI tiles.
- `scrolled_frame(parent)` — Returns `(outer, inner)` where `outer` is a Canvas+Scrollbar combo and `inner` is the scrollable content frame. Mouse-wheel binding is attached globally via `bind_all`.
- `card_frame`, `section_label`, `form_label`, `entry_field`, `accent_button`, `danger_button` — Thin wrappers that bake theme colours in so callers stay clean.

---

## 4. `ui/auth.py`

**Role:** Login and user registration screens in a modal `Toplevel` window.

### Techniques

- **Tab-switcher with Radiobutton** (`indicatoron=False`) — gives a pill-button look without custom drawing.
- **Scrolled registration form** via `theme.scrolled_frame()` — accommodates many fields without fixed-height constraints.
- **SHA-256 password hashing** (`database.hash_password`) — passwords are never stored in plain text; the hash is compared at login too.
- **`grab_set()`** — Makes the auth window modal; the user cannot interact with the main window until login succeeds.
- **Callback pattern:** `on_login_success(user_dict)` is passed in at construction — `AuthWindow` knows nothing about the main app frame, keeping coupling minimal.

---

## 5. `ui/budget.py`

**Role:** Three-tab budget tracker — Overview (KPI cards + charts), Income ledger, Expense ledger.

### Tab: Overview

**How totals are computed (post-fix):**
```
income  = db.get_total_income(user_id)          # SUM of INCOME table
expense = db.get_total_expense(user_id)          # SUM of EXPENSES + EXPENSE_ENTRIES
savings = max(0, income - expense)
sav_rate = (savings / income × 100) if income > 0 else 0
```
This is the authoritative savings rate shown in the KPI cards.

### Tab: Income (`_tab_income`)

- **Form + Table split** layout (side-by-side using `pack(side="left")`).
- `_add_income()` — validates source, amount > 0, date; calls `db.add_income()`; refreshes tree.
- `_refresh_income()` — rebuilds `Treeview` rows from `db.get_incomes()`; appends a bold "TOTAL" row.
- **CSV Import/Export** delegated to `utils.file_io`.

### Tab: Expenses (`_tab_expense`)

Two distinct sub-sections:

| Sub-section | Table | Purpose |
|---|---|---|
| Monthly Categories Form | `EXPENSES` | Fixed monthly buckets (HRA, DA, Utilities, Insurance, Entertainment, Extra). One row per user, upserted on save. |
| Dated Expense Ledger | `EXPENSE_ENTRIES` | Individual transactions with category, amount, date, and optional note. |

- **Live total** (`_update_exp_total`) — `<KeyRelease>` on every category entry recalculates the running total label instantly.
- **Month/Year filter** on the ledger: client-side filtering of rows returned by `db.get_expense_entries()` — no extra DB query needed.
- `_save_expense()` calls `db.upsert_expense()` (UPDATE if row exists, INSERT otherwise).
- `_add_expense_entry()` calls `db.add_expense_entry()` then refreshes the ledger tree.

---

## 6. `ui/health.py`

**Role:** Financial health dashboard with 5 tabs: Health Score, Recommendations, Goals, Portfolio, PDF Report.

### Tab: Health Score

- Calls `compute_health_score(user_id)` from `utils/engine.py` which returns a dict of component scores.
- **Score bar visualisation:** For each component a `tk.Frame` of fixed width (240 px) is used as the track; an inner `tk.Frame` with calculated width (`int(240 × val/max)`) is placed via `.place()` — no canvas needed.
- **Big score hero card:** Score number rendered at 56pt bold; colour from `score_label()` (green/yellow/orange/red).

### Tab: Recommendations

- Calls `generate_recommendations(user_id)` → sorted list of `{priority, title, detail, action, icon}` dicts.
- Priority badge coloured by position in `prio_colors` list.
- Calls `suggest_investments(user_id)` → 4 suggested SIP allocations with monthly amounts.

### Tab: Goals

- Form stores goals via `db.add_goal()`; `goal_savings_plan()` in `engine.py` computes SIP/weekly/daily/lumpsum figures using the **Future Value of Annuity** formula.
- **FV Annuity formula:** `SIP = Goal × r / ((1+r)^n − 1)` where `r` = monthly rate, `n` = months.

### Tab: Portfolio

- Add Investment form computes `current_value = amount × (1 + return_pct/100)^years_held` (compound annual growth approximation).
- Charts: `portfolio_allocation_pie` and `pnl_chart` from `analytics/charts.py`.
- Investment table uses Treeview tags (`"gain"` / `"loss"`) to colour rows green/red based on P&L sign.

### Tab: PDF Report

- Delegates to `reports/pdf_report.py`; user browses for save path or defaults to `~/Documents/`.

---

## 7. `ui/trading.py`

**Role:** 6-tab trading and market analysis tool.

### Tab: Charts

- Renders a **simulated OHLC dataset** (`simulate_ohlc()` from `indicators.py`) based on the selected stock's `unit_price` as seed.
- Full technical chart includes: Candlesticks, EMA 9/20/50, Bollinger Bands, Volume bars, RSI, MACD — all in one `render_technical_chart()` call.

### Tab: Search & Compare

- Loads all Stocks, Mutual Funds, Bonds, Commodities, FDs into a single `Treeview` with colour-coded tags per type.
- **Multi-select compare:** Ctrl+Click selects multiple rows; `_compare_selected()` shows a side-by-side field grid and highlights the best return.
- **Riskometer gauge** (`riskometer()`) renders a half-circle arc chart using matplotlib `fill_between` on an `off`-axis polar-like layout.

### Tab: Options Greeks (`_tab_options`)

- **Black-Scholes model** (`options/black_scholes.py`) calculates Call/Put price and all 5 Greeks.
- Inputs: Spot (S), Strike (K), Volatility σ, Time T (years), Risk-free rate r.
- ITM/ATM/OTM moneyness determined by comparing S vs K.

### Tab: Strategies

- Dropdown of 10 pre-defined strategies from `strategies/payoff.py`.
- `render_payoff()` plots profit/loss over a ±40% price range using matplotlib with green/red fill.

### Tab: Candlesticks

- `CS_PATTERNS` — 20 candlestick patterns, each with: name, type (Bullish/Bearish/Neutral), signal emoji, description, interpretation.
- `draw_candlestick_pattern()` in `analytics/charts.py` draws a representative diagram on a `tk.Canvas` using primitives (`create_line`, `create_rectangle`).

### Tab: Chart Patterns

- `CP_PATTERNS` — 18 chart patterns (Reversal / Continuation).
- Same draw system as candlesticks via `draw_candlestick_pattern()` with different branches for chart-level shapes (triangles, wedges, H&S, etc.).

---

## 8. `ui/education.py`

**Role:** Interactive financial education with 5 topics, quizzes, and a PDF certificate.

### Topics

| Topic | Key Concepts Covered |
|---|---|
| Mutual Funds 101 | NAV, SIP, ELSS, Expense Ratio, Fund Types |
| Stocks & Equity | P/E, EPS, Market Cap, Order Types, Indices |
| Options Trading Basics | Calls/Puts, Strike, Premium, Greeks, Safe Strategies |
| Fixed Income & Bonds | G-Secs, FD, PPF, YTM, Duration, Credit Rating |
| Personal Finance Basics | Emergency Fund, Insurance, 50-30-20 Rule, Debt, Retirement |

### Quiz System

- Each topic has 3 multiple-choice questions stored as dicts in the `TOPICS` constant.
- `_submit_quiz()` tallies correct answers **cumulatively** across topics; `topic_scores` dict tracks per-topic performance.
- **Certification threshold:** 80% overall AND all 5 topics attempted.

### Certificate Generation

- Uses **ReportLab** to generate a landscape A4 PDF.
- Includes: Trophy icon, user name (from DB), score table, module list, unique `cert_id` (MD5 of user_id + timestamp, uppercase hex), date.
- Styled with `ParagraphStyle` objects — `TA_CENTER` alignment for a formal certificate layout.

### Techniques

- **Scrolled content:** `theme.scrolled_frame()` for both quiz and certification tabs.
- **Live progress refresh:** `_refresh_cert_tab()` is called after every quiz submission — updates progress bars and unlocks the download button when criteria are met.

---

## 9. `analytics/charts.py`

**Role:** All matplotlib charts embedded in tkinter via `FigureCanvasTkAgg`, plus the canvas-based candlestick/chart pattern diagrams.

### Charts

| Function | Chart Type | Data Source |
|---|---|---|
| `income_expense_chart` | Grouped bar (3 bars) | `db.get_total_income`, `db.get_total_expense` |
| `expense_breakdown_pie` | Pie chart | `db.get_expense` (category breakdown) |
| `monthly_income_expense_bar` | Grouped bar by month | `db.get_monthly_income_summary`, `db.get_monthly_expense_summary` |
| `portfolio_allocation_pie` | Pie chart | `db.get_investment_by_type` |
| `investment_growth_chart` | Grouped bar (invested vs current) | `db.get_investments` |
| `pnl_chart` | Bar chart (gains/losses) | `db.get_investments` |
| `riskometer` | Half-gauge (arc + arrow) | risk_label string |
| `draw_candlestick_pattern` | Canvas primitives | Pattern name string |

### Key Techniques

- **`_colors()` helper** — detects dark vs light mode by checking `T["bg"]` value; returns a consistent colour map for all charts so they theme correctly.
- **`_style_fig_ax(fig, ax)`** — applies dark/light background, tick colours, grid colour to any `(fig, ax)` pair.
- **`_embed(fig, parent)`** — wraps `FigureCanvasTkAgg(fig, master=parent)` and returns the tk widget; all chart functions return this widget so callers can `.pack()` it.
- **`tight_layout=True`** on all `Figure()` calls — prevents label clipping in varying window sizes.
- **Value labels on bars** — `ax.text()` positioned at `bar.get_height() + max_val * 0.02` for consistent offset.

### CAGR & XIRR

- `calc_cagr(bv, ev, years)` — `((ev/bv)^(1/years) − 1) × 100`
- `calc_xirr(cashflows, dates)` — Newton-Raphson iteration on NPV equation; converges to true annualised return for irregular cashflows.

---

## 10. `analytics/indicators.py`

**Role:** Technical indicator calculations and the full multi-panel technical chart.

### Indicators

| Indicator | Algorithm |
|---|---|
| **EMA** | Exponential: `EMA_i = price_i × k + EMA_{i-1} × (1-k)` where `k = 2/(period+1)` |
| **SMA** | Simple rolling mean over `period` bars |
| **RSI (14)** | Wilder smoothing of average gains/losses; `RSI = 100 − 100/(1 + RS)` |
| **MACD (12,26,9)** | EMA(12) − EMA(26) = MACD line; EMA(9) of MACD = signal; histogram = MACD − signal |
| **Bollinger Bands (20, 2σ)** | Middle = SMA(20); Upper = SMA + 2×std; Lower = SMA − 2×std |

### `simulate_ohlc(seed_price, n=60)`

Generates synthetic OHLC data using `np.random.normal(0, 0.015)` daily returns on a GBM-like random walk. `np.random.seed(42)` ensures reproducibility so the chart looks the same each time a stock is loaded.

### `render_technical_chart(parent_frame, stock_name, data)`

4-panel `plt.subplots` layout with height ratios `[3,1,1,1]`:
1. Candlestick + EMA 9/20/50 + Bollinger Bands
2. Volume bars (green/red by candle direction)
3. RSI with overbought (70) / oversold (30) shading
4. MACD line + signal + histogram

---

## 11. `utils/engine.py`

**Role:** Financial intelligence layer — health scoring, recommendations, goal planning, investment suggestions.

### `compute_health_score(user_id)` → dict

Returns total score (0–100) and 4 component scores:

| Component | Max | Formula |
|---|---|---|
| **Savings Rate** | 30 pts | `savings_rate × 100 × 0.3` capped at 30 |
| **Investment Return** | 25 pts | `ROI × 100 × 0.5` capped at 25 (ROI = (current−invested)/invested) |
| **Diversification** | 20 pts | `n_asset_types × 5` capped at 20 |
| **Expense Control** | 25 pts | 25 if expense_ratio < 50%, 15 if < 70%, 8 if < 90%, else 2 |

**Total expense used:** `db.get_total_expense(user_id)` which sums BOTH the fixed monthly categories AND all dated expense entries.

### `generate_recommendations(user_id)` → list[dict]

Rule-based engine with 7 possible recommendations (top 5 returned):
1. Emergency Fund — always shown; quantifies 6× monthly expense corpus
2. Insurance — shown if `db.has_insurance()` returns False
3. Savings Rate < 20% — shown with current % and gap
4. Diversify Portfolio — shown if fewer than 3 asset types
5. Start SIP — shown if invested < 3× monthly income
6. Gold Allocation — shown if no COMMODITY investments
7. Avoid High Risk — always shown

### `goal_savings_plan(goal_amount, duration_months, expected_return_pct)` → dict

**Future Value of Annuity (FVA):**
```
r = annual_rate / 12        (monthly rate)
SIP = FV × r / ((1+r)^n − 1)
```
Also returns: daily (`SIP/30`), weekly (`SIP/4.33`), lumpsum (`FV/(1+r)^n`), total invested, and implied returns.

### `suggest_investments(user_id)` → list[dict]

Fixed 4-instrument allocation from savings × 30%:
- 40% → Nifty 50 ETF (Low risk, 5+ years)
- 30% → Flexi Cap MF (Medium risk, 5+ years)
- 10% → Digital Gold (Low risk, 3+ years)
- 20% → Liquid/Short Duration MF (Low risk, 1-3 years)

---

## 12. `utils/file_io.py`

**Role:** CSV import and export for income and investment records.

### Functions

| Function | Direction | Table |
|---|---|---|
| `export_income_csv(user_id)` | DB → CSV | `INCOME` |
| `export_investments_csv(user_id)` | DB → CSV | `INVESTMENT` |
| `import_income_csv(user_id)` | CSV → DB | `INCOME` |

### Techniques

- **`tkinter.filedialog`** for save/open path selection — no hard-coded paths.
- **`csv.DictWriter`** — uses the dict keys from the first row as headers, making it schema-flexible.
- **`csv.DictReader`** for import — maps column names to `db.add_income()` parameters; rows that fail are silently skipped (`except: continue`) so a partially valid CSV still imports successfully.
- Default filename includes `user_id` and today's date for uniqueness.

---

## 13. `options/black_scholes.py`

**Role:** Black-Scholes option pricing model and all 5 Greeks.

### Model

The Black-Scholes model prices European options (no early exercise). Key variables:
- **S** = Spot price
- **K** = Strike price
- **T** = Time to expiry (years)
- **r** = Risk-free rate (annual, continuous)
- **σ** = Implied volatility

```
d1 = [ln(S/K) + (r + σ²/2)T] / (σ√T)
d2 = d1 − σ√T

Call = S·N(d1) − K·e^(−rT)·N(d2)
Put  = K·e^(−rT)·N(−d2) − S·N(−d1)
```

`scipy.stats.norm.cdf` provides the standard normal CDF `N(·)`.

### Greeks

| Greek | Formula | Meaning |
|---|---|---|
| **Delta Δ** | `N(d1)` for call, `N(d1)−1` for put | Price sensitivity per ₹1 move in spot |
| **Gamma Γ** | `N'(d1) / (S·σ·√T)` | Rate of delta change; highest ATM |
| **Theta Θ** | `−(S·N'(d1)·σ)/(2√T) ∓ r·K·e^(−rT)·N(±d2)` / 365 | Daily time decay (negative) |
| **Vega υ** | `S·N'(d1)·√T / 100` | Change per 1% move in volatility |
| **Rho ρ** | `K·T·e^(−rT)·N(±d2) / 100` | Change per 1% move in risk-free rate |

Guard: if `T ≤ 0` or `σ ≤ 0`, all Greeks return 0 (option at/past expiry).

---

## 14. `strategies/payoff.py`

**Role:** Options strategy payoff diagrams over a ±40% price range.

### Strategies Defined (10)

| Strategy | Construction | Outlook |
|---|---|---|
| Long Call | Buy 1 Call | Bullish, unlimited upside |
| Long Put | Buy 1 Put | Bearish |
| Covered Call | Own stock + Sell 1 Call | Neutral/mildly bullish, income |
| Protective Put | Own stock + Buy 1 Put | Bullish with downside insurance |
| Bull Call Spread | Buy lower-K Call + Sell higher-K Call | Moderately bullish, limited risk |
| Bear Put Spread | Buy higher-K Put + Sell lower-K Put | Moderately bearish, limited risk |
| Long Straddle | Buy Call + Put at same K | Neutral — profits from big move either way |
| Long Strangle | Buy OTM Call + OTM Put | Cheaper straddle; needs bigger move |
| Butterfly | Buy ITM + Sell 2×ATM + Buy OTM Call | Neutral — profit in narrow range |
| Iron Condor | Sell OTM Call Spread + Sell OTM Put Spread | Range-bound — collect premium |

### Technique

`_payoff(strategy, S_range, spot, K, premium_call, premium_put)` iterates over 300 price points from `spot×0.6` to `spot×1.4` and computes P&L at expiry using the intrinsic value formula for each leg.

`render_payoff()` gets call/put prices from `black_scholes.py`, then:
- Plots the P&L curve (`ax.plot`)
- Shades profit regions green, loss regions red (`ax.fill_between`)
- Marks strike and spot with vertical dotted lines

---

## 15. `reports/pdf_report.py`

**Role:** Generates a comprehensive A4 PDF financial report using ReportLab.

### Sections in the Report

1. **Cover** — FinVault Pro header with date
2. **User Profile** — Name, email, phone, city, DOB from `USERS` table
3. **Financial Health Score** — Overall score + 4 component scores in a styled table
4. **Financial Summary** — Income, expense, savings, invested, current value, gain/loss
5. **Portfolio Summary** — Up to 10 investments with gain/loss per row (coloured)
6. **Financial Goals** — All goals with target, duration, type, expected return
7. **Recommendations** — Top 5 from `generate_recommendations()` with action items

### Techniques

- **`SimpleDocTemplate`** with `A4` pagesize and 2 cm margins.
- **`ParagraphStyle`** objects defined for H1/H2/body/sub — consistent typography throughout.
- **`Table` + `TableStyle`** for all data grids — supports `ROWBACKGROUNDS`, `GRID`, `FONTNAME`, `TEXTCOLOR`, `ALIGN` commands.
- **`HRFlowable`** for section dividers (teal coloured lines).
- Output path defaults to `~/Documents/FinVault_Report_{user_id}_{timestamp}.pdf` if not specified.

---

## 16. How Expense & Savings Are Calculated

This section explains the **complete data flow** from user input to displayed numbers.

### Two Expense Data Sources

```
┌─────────────────────────────────────────────────────────┐
│                    EXPENSES table                        │
│  One row per user. Fixed monthly category amounts:       │
│  HRA | DA | Utilities | Insurance | Entertainment | Extra│
│  Saved via "Save All Expenses" button in Budget tab.     │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
              get_total_expense_categories(user_id)
                   = SUM of all 6 fields

┌─────────────────────────────────────────────────────────┐
│                 EXPENSE_ENTRIES table                     │
│  Many rows per user. Individual dated transactions:       │
│  Category | Amount | Date | Note                         │
│  Added via "Add Expense Entry" form in Budget tab.        │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
              get_total_expense_entries(user_id)
                   = SUM(amount) of all rows

                        │
                ┌───────┴──────────┐
                │  get_total_expense(user_id)  │
                │  = categories + entries       │
                └───────────────────────────────┘
                        │
          ┌─────────────┴─────────────┐
          │                           │
          ▼                           ▼
  Budget Overview              Health Score Engine
  ─────────────────            ────────────────────
  expense stat card            compute_health_score()
  savings stat card            generate_recommendations()
  savings rate %               suggest_investments()
  income_expense_chart()
```

### Savings Rate Formula

```
savings      = max(0, total_income − total_expense)
savings_rate = (savings / total_income) × 100   [if income > 0, else 0]
```

### Why This Matters

Before the fix, `total_expense` only counted the fixed monthly category form.
Any expense entered via the dated ledger ("Add Expense Entry") was **invisible** to the savings rate and health score calculations.

After the fix, **every expense entry a user records — whether in the fixed monthly form or the daily ledger — is included in the savings rate and health score**. This mirrors exactly how total income works: every income record in the `INCOME` table is summed, regardless of type or date.
