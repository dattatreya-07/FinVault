"""
utils/engine.py — Financial Health Score + Recommendation Engine
"""
import database as db

# ── Financial Health Score (0-100) ────────────────────────────────────────────
def compute_health_score(user_id: int) -> dict:
    income   = float(db.get_total_income(user_id) or 0)
    expense  = float(db.get_total_expense(user_id) or 0)
    invested = float(db.get_total_invested(user_id) or 0)
    current  = float(db.get_total_current_value(user_id) or 0)
    inv_types = db.get_investment_by_type(user_id)

    # Savings score (30%)
    if income > 0:
        savings_rate = max(0, (income - expense) / income)
        savings_score = min(30, savings_rate * 100 * 0.3)
    else:
        savings_score = 0

    # Investment score (25%) — based on return
    if invested > 0:
        roi = (current - invested) / invested
        invest_score = min(25, roi * 100 * 0.5)
        invest_score = max(0, invest_score)
    else:
        invest_score = 0

    # Diversification score (20%) — number of asset types
    n_types = len(inv_types)
    divers_score = min(20, n_types * 5)

    # Expense control score (25%) — lower expense ratio = higher score
    if income > 0:
        expense_ratio = expense / income
        if expense_ratio < 0.5:
            exp_score = 25
        elif expense_ratio < 0.7:
            exp_score = 15
        elif expense_ratio < 0.9:
            exp_score = 8
        else:
            exp_score = 2
    else:
        exp_score = 0

    total = savings_score + invest_score + divers_score + exp_score
    total = round(min(100, max(0, total)), 1)

    return {
        "total":          total,
        "savings_score":  round(savings_score, 1),
        "invest_score":   round(invest_score, 1),
        "divers_score":   round(divers_score, 1),
        "expense_score":  round(exp_score, 1),
        "income":         income,
        "expense":        expense,
        "invested":       invested,
        "current_value":  current,
        "n_asset_types":  n_types,
    }

def score_label(score: float) -> tuple[str, str]:
    if score >= 80:
        return "Excellent 🟢", "#00e676"
    elif score >= 60:
        return "Good 🟡", "#ffeb3b"
    elif score >= 40:
        return "Average 🟠", "#ff9800"
    else:
        return "Needs Work 🔴", "#ff5252"

# ── Recommendation Engine ─────────────────────────────────────────────────────
def generate_recommendations(user_id: int) -> list[dict]:
    income   = float(db.get_total_income(user_id) or 0)
    expense  = float(db.get_total_expense(user_id) or 0)
    has_ins  = db.has_insurance(user_id)

    invested = float(db.get_total_invested(user_id) or 0)
    inv_types = db.get_investment_by_type(user_id)
    n_types  = len(inv_types)
    savings  = max(0, income - expense)
    recs     = []

    # 1. Emergency fund
    recs.append({
        "priority": 1,
        "title": "Build Emergency Fund",
        "detail": f"Maintain 6 months of expenses (₹{expense*6:,.0f}) in liquid instruments like Liquid MFs or FDs.",
        "action": "Open a Liquid Mutual Fund or FD for emergency corpus.",
        "icon": "🛡️"
    })

    # 2. Insurance
    if not has_ins:
        recs.append({
            "priority": 2,
            "title": "Get Term + Health Insurance",
            "detail": "You have no insurance recorded. A term plan (₹1Cr) costs ~₹8,000/yr. Health cover prevents financial shocks.",
            "action": "Add insurance expense and purchase a term + health cover.",
            "icon": "🏥"
        })

    # 3. Savings rate
    if income > 0:
        savings_rate = savings / income
        if savings_rate < 0.2:
            recs.append({
                "priority": 3,
                "title": "Increase Savings Rate to 20%+",
                "detail": f"Current savings rate: {savings_rate*100:.1f}%. Target: 20%+. Consider cutting discretionary expenses.",
                "action": "Review and reduce entertainment and extra expenses by 20%.",
                "icon": "💰"
            })

    # 4. Diversify portfolio
    if n_types < 3:
        recs.append({
            "priority": 4,
            "title": "Diversify Portfolio",
            "detail": f"Only {n_types} asset type(s) detected. A diversified portfolio includes Equity, Debt, Gold, and International funds.",
            "action": "Add Nifty 50 ETF + Debt MF + Digital Gold to your portfolio.",
            "icon": "📊"
        })

    # 5. Start SIP
    if invested < income * 3:
        monthly_sip = round(savings * 0.3 / 100) * 100
        recs.append({
            "priority": 5,
            "title": "Start SIP Investment",
            "detail": f"Invest at least 30% of savings (₹{monthly_sip:,.0f}/month) via SIP in index funds for long-term wealth creation.",
            "action": f"Set up SIP of ₹{monthly_sip:,.0f}/month in Nifty 50 Index Fund.",
            "icon": "📈"
        })

    # 6. Gold allocation
    has_gold = any(r["instrument_type"] == "COMMODITY" for r in inv_types)
    if not has_gold:
        recs.append({
            "priority": 6,
            "title": "Allocate 5-10% to Gold",
            "detail": "Gold acts as a hedge against inflation and market volatility. Digital Gold and Gold ETFs are low-cost options.",
            "action": "Invest 5% of portfolio in Digital Gold or Gold ETF.",
            "icon": "🥇"
        })

    # 7. Avoid risky instruments
    recs.append({
        "priority": 7,
        "title": "Avoid High-Risk Instruments",
        "detail": "Stay away from intraday trading, F&O without hedging, and leveraged products (MTF). Focus on long-term wealth.",
        "action": "Review current investments and remove speculative positions.",
        "icon": "⚠️"
    })

    return recs[:5]  # Top 5

# ── Goal Planning Calculator ──────────────────────────────────────────────────
def goal_savings_plan(goal_amount: float, duration_months: int,
                      expected_return_pct: float) -> dict:
    r = expected_return_pct / 100 / 12   # monthly rate
    n = duration_months

    if r == 0:
        monthly_sip = goal_amount / n
    else:
        monthly_sip = goal_amount * r / ((1 + r)**n - 1)

    daily  = monthly_sip / 30
    weekly = monthly_sip / 4.33

    # Lumpsum needed now
    if r == 0:
        lumpsum = goal_amount
    else:
        lumpsum = goal_amount / (1 + r)**n

    return {
        "monthly_sip": round(monthly_sip, 2),
        "weekly":      round(weekly, 2),
        "daily":       round(daily, 2),
        "lumpsum":     round(lumpsum, 2),
        "total_invested_sip": round(monthly_sip * n, 2),
        "total_returns_sip":  round(goal_amount - monthly_sip * n, 2),
    }

# ── Investment Suggestion Engine ──────────────────────────────────────────────
def suggest_investments(user_id: int) -> list[dict]:
    income   = float(db.get_total_income(user_id) or 0)
    expense  = float(db.get_total_expense(user_id) or 0)
    savings  = max(0, income - expense)
    monthly  = round(savings * 0.3 / 500) * 500
    monthly  = max(500, monthly)

    suggestions = [
        {
            "type": "ETF",
            "name": "Nifty 50 ETF",
            "why":  "Low cost, diversified large-cap exposure. Ideal for beginners.",
            "amount": monthly * 0.4,
            "risk": "Low",
            "horizon": "5+ years",
        },
        {
            "type": "Mutual Fund",
            "name": "Flexi Cap Fund (e.g., Parag Parikh)",
            "why":  "Diversified across market caps and international. Good for wealth creation.",
            "amount": monthly * 0.3,
            "risk": "Medium",
            "horizon": "5+ years",
        },
        {
            "type": "Digital Gold",
            "name": "Digital Gold / Gold ETF",
            "why":  "Inflation hedge. Invest 5-10% of portfolio.",
            "amount": monthly * 0.1,
            "risk": "Low",
            "horizon": "3+ years",
        },
        {
            "type": "Debt MF",
            "name": "Liquid / Short Duration Mutual Fund",
            "why":  "Stable returns (6-7%). Better than savings account for emergency corpus.",
            "amount": monthly * 0.2,
            "risk": "Low",
            "horizon": "1-3 years",
        },
    ]
    return suggestions
