"""
database.py — Oracle DB connection + all query helpers (oracledb thin mode)
FIX: All bind params use tuples (not int-keyed dicts) — oracledb positional
     bind variables require a list/tuple, not a dict with integer keys.
"""
import oracledb
import hashlib

# ── Connection config ─────────────────────────────────────────────────────────
DB_USER     = "C##project_user"
DB_PASSWORD = "1234"
DB_DSN      = "localhost:1521/XE"   # adjust service name as needed

def get_connection():
    return oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)

# ── Utility ───────────────────────────────────────────────────────────────────
def hash_password(plain: str) -> str:
    return hashlib.sha256(plain.encode()).hexdigest()

def _next_id(cur, table: str, pk_col: str) -> int:
    cur.execute(f"SELECT NVL(MAX({pk_col}),0)+1 FROM {table}")
    return cur.fetchone()[0]

def _exec(sql: str, params: tuple | list | None = None, fetch: str = "none"):
    """
    Generic execute helper.
    params: tuple or list of positional bind values  (NOT a dict)
    fetch : 'all' | 'one' | 'none'
    """
    conn = get_connection()
    cur  = conn.cursor()
    try:
        cur.execute(sql, params or [])
        if fetch == "all":
            cols = [c[0].lower() for c in cur.description]
            return [dict(zip(cols, row)) for row in cur.fetchall()]
        elif fetch == "one":
            cols = [c[0].lower() for c in cur.description]
            row  = cur.fetchone()
            return dict(zip(cols, row)) if row else None
        else:
            conn.commit()
            return cur.rowcount
    finally:
        cur.close()
        conn.close()

_EXPENSES_SCHEMA_MODE: str | None = None  # 'ledger' | 'legacy'
_INCOME_SCHEMA_MODE: str | None = None    # 'identity' | 'legacy'

def _ensure_expense_entries_table():
    """
    Create legacy EXPENSE_ENTRIES table if it doesn't exist.
    Some users still have old DB installs where expenses were split across:
    - EXPENSES (fixed columns)
    - EXPENSE_ENTRIES (dated ledger)
    """
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """BEGIN
                 EXECUTE IMMEDIATE '
                   CREATE TABLE EXPENSE_ENTRIES (
                     expense_entry_id NUMBER PRIMARY KEY,
                     user_id          NUMBER NOT NULL,
                     category         VARCHAR2(50) NOT NULL,
                     amount           NUMBER NOT NULL,
                     expense_date     DATE NOT NULL,
                     note             VARCHAR2(250),
                     FOREIGN KEY (user_id) REFERENCES USERS(user_id)
                   )';
               EXCEPTION
                 WHEN OTHERS THEN
                   IF SQLCODE != -955 THEN RAISE; END IF;
               END;"""
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

def _detect_expenses_schema_mode() -> str:
    """
    Returns:
    - 'ledger': EXPENSES has AMOUNT column (corrected schema)
    - 'legacy': EXPENSES does not have AMOUNT column (old fixed-column schema)
    """
    global _EXPENSES_SCHEMA_MODE
    if _EXPENSES_SCHEMA_MODE in ("ledger", "legacy"):
        return _EXPENSES_SCHEMA_MODE

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """SELECT COUNT(*)
               FROM USER_TAB_COLUMNS
               WHERE TABLE_NAME = 'EXPENSES'
                 AND COLUMN_NAME = 'AMOUNT'"""
        )
        has_amount = int(cur.fetchone()[0] or 0) > 0
        _EXPENSES_SCHEMA_MODE = "ledger" if has_amount else "legacy"
        return _EXPENSES_SCHEMA_MODE
    except Exception:
        # If anything goes wrong, assume legacy to avoid crashing on AMOUNT queries.
        _EXPENSES_SCHEMA_MODE = "legacy"
        return _EXPENSES_SCHEMA_MODE
    finally:
        cur.close()
        conn.close()

def _reset_expenses_schema_cache():
    """Useful after running setup SQL; forces re-detection."""
    global _EXPENSES_SCHEMA_MODE
    _EXPENSES_SCHEMA_MODE = None

def _detect_income_schema_mode() -> str:
    """
    Returns:
    - 'identity': INCOME_ID is identity-generated
    - 'legacy'  : INCOME_ID must be provided manually
    """
    global _INCOME_SCHEMA_MODE
    if _INCOME_SCHEMA_MODE in ("identity", "legacy"):
        return _INCOME_SCHEMA_MODE

    conn = get_connection()
    cur = conn.cursor()
    try:
        # If INCOME_ID is an identity column, it will appear here.
        cur.execute(
            """SELECT COUNT(*)
               FROM USER_TAB_IDENTITY_COLS
               WHERE TABLE_NAME='INCOME'
                 AND COLUMN_NAME='INCOME_ID'"""
        )
        is_ident = int(cur.fetchone()[0] or 0) > 0
        _INCOME_SCHEMA_MODE = "identity" if is_ident else "legacy"
        return _INCOME_SCHEMA_MODE
    except Exception:
        # safest: assume legacy (requires explicit income_id)
        _INCOME_SCHEMA_MODE = "legacy"
        return _INCOME_SCHEMA_MODE
    finally:
        cur.close()
        conn.close()

def _reset_income_schema_cache():
    global _INCOME_SCHEMA_MODE
    _INCOME_SCHEMA_MODE = None

def _ensure_expenses_table():
    """
    Create EXPENSES (new schema) if it doesn't exist.
    This prevents runtime crashes when users haven't re-run setup SQL yet.
    """
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """BEGIN
                 EXECUTE IMMEDIATE '
                   CREATE TABLE EXPENSES (
                     expense_id   NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                     user_id      NUMBER,
                     category     VARCHAR2(50),
                     amount       NUMBER,
                     expense_date DATE,
                     note         VARCHAR2(250),
                     FOREIGN KEY (user_id) REFERENCES USERS(user_id)
                   )';
               EXCEPTION
                 WHEN OTHERS THEN
                   IF SQLCODE != -955 THEN RAISE; END IF; -- ORA-00955 name already used
               END;"""
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

def _ensure_salary_details_table():
    """Create SALARY_DETAILS if it doesn't exist."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """BEGIN
                 EXECUTE IMMEDIATE '
                   CREATE TABLE SALARY_DETAILS (
                     salary_id        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                     user_id          NUMBER,
                     basic_salary     NUMBER,
                     hra              NUMBER,
                     da               NUMBER,
                     other_allowance  NUMBER,
                     gross_salary     NUMBER,
                     FOREIGN KEY (user_id) REFERENCES USERS(user_id)
                   )';
               EXCEPTION
                 WHEN OTHERS THEN
                   IF SQLCODE != -955 THEN RAISE; END IF;
               END;"""
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

def _ensure_tax_calculation_table():
    """Create TAX_CALCULATION if it doesn't exist."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """BEGIN
                 EXECUTE IMMEDIATE '
                   CREATE TABLE TAX_CALCULATION (
                     calc_id        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                     user_id        NUMBER,
                     taxable_income NUMBER,
                     income_tax     NUMBER,
                     cess           NUMBER,
                     total_tax      NUMBER,
                     created_at     DATE
                   )';
               EXCEPTION
                 WHEN OTHERS THEN
                   IF SQLCODE != -955 THEN RAISE; END IF;
               END;"""
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

def _ensure_user_profile_table():
    """Create USER_PROFILE if it doesn't exist."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """BEGIN
                 EXECUTE IMMEDIATE '
                   CREATE TABLE USER_PROFILE (
                     user_id        NUMBER PRIMARY KEY,
                     pan_no         VARCHAR2(20),
                     aadhaar_no     VARCHAR2(20),
                     employer_name  VARCHAR2(150),
                     designation    VARCHAR2(80),
                     address_line1  VARCHAR2(150),
                     address_line2  VARCHAR2(150),
                     city           VARCHAR2(60),
                     state          VARCHAR2(60),
                     pincode        VARCHAR2(12),
                     created_at     DATE,
                     updated_at     DATE,
                     FOREIGN KEY (user_id) REFERENCES USERS(user_id)
                   )';
               EXCEPTION
                 WHEN OTHERS THEN
                   IF SQLCODE != -955 THEN RAISE; END IF;
               END;"""
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

def _ensure_tax_calculation_details_table():
    """Create TAX_CALCULATION_DETAILS if it doesn't exist."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """BEGIN
                 EXECUTE IMMEDIATE '
                   CREATE TABLE TAX_CALCULATION_DETAILS (
                     detail_id              NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                     calc_id                NUMBER,
                     user_id                NUMBER,
                     fy                     VARCHAR2(9),
                     regime                 VARCHAR2(10),
                     gross_salary           NUMBER,
                     standard_deduction     NUMBER,
                     basic_plus_da          NUMBER,
                     hra_received           NUMBER,
                     rent_paid              NUMBER,
                     is_metro               NUMBER(1),
                     hra_exempt             NUMBER,
                     deduction_80c          NUMBER,
                     deduction_80d          NUMBER,
                     deduction_nps_80ccd1b  NUMBER,
                     other_deductions       NUMBER,
                     taxable_income         NUMBER,
                     tax_before_rebate      NUMBER,
                     rebate_87a             NUMBER,
                     tax_after_rebate       NUMBER,
                     cess                   NUMBER,
                     total_tax              NUMBER,
                     created_at             DATE,
                     FOREIGN KEY (calc_id) REFERENCES TAX_CALCULATION(calc_id),
                     FOREIGN KEY (user_id) REFERENCES USERS(user_id)
                   )';
               EXCEPTION
                 WHEN OTHERS THEN
                   IF SQLCODE != -955 THEN RAISE; END IF;
               END;"""
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

# ── AUTH ──────────────────────────────────────────────────────────────────────
def register_user(name, dob, phone, email, city, pincode, street, door_no, password):
    conn = get_connection()
    cur  = conn.cursor()
    try:
        uid = _next_id(cur, "USERS", "user_id")
        cur.execute(
            """INSERT INTO USERS(user_id,user_name,dob,phone_num,email,
                                 city,pincode,street,door_no,password)
               VALUES(:1,:2,TO_DATE(:3,'YYYY-MM-DD'),:4,:5,:6,:7,:8,:9,:10)""",
            (uid, name, dob, phone, email,
             city, pincode, street, door_no, hash_password(password))
        )
        conn.commit()
        return uid
    finally:
        cur.close()
        conn.close()

def login_user(email: str, password: str):
    return _exec(
        "SELECT * FROM USERS WHERE email=:1 AND password=:2",
        (email, hash_password(password)),
        fetch="one"
    )

def get_user(user_id: int):
    return _exec("SELECT * FROM USERS WHERE user_id=:1", (user_id,), fetch="one")

# ── INCOME ────────────────────────────────────────────────────────────────────
def add_income(user_id, source, amount, income_type, income_date):
    conn = get_connection()
    cur  = conn.cursor()
    try:
        mode = _detect_income_schema_mode()
        if mode == "legacy":
            iid = _next_id(cur, "INCOME", "income_id")
            cur.execute(
                """INSERT INTO INCOME(income_id, source, amount, income_type, income_date, user_id)
                   VALUES(:1,:2,:3,:4,TO_DATE(:5,'YYYY-MM-DD'),:6)""",
                (iid, source, amount, income_type, income_date, user_id)
            )
        else:
            cur.execute(
                """INSERT INTO INCOME(user_id, source, amount, income_type, income_date)
                   VALUES(:1,:2,:3,:4,TO_DATE(:5,'YYYY-MM-DD'))""",
                (user_id, source, amount, income_type, income_date)
            )
        conn.commit()
    except oracledb.DatabaseError as e:
        # If schema detection was wrong, auto-fallback.
        if "ORA-01400" in str(e) and "INCOME_ID" in str(e).upper():
            _reset_income_schema_cache()
            # force legacy insert on retry
            _INCOME_SCHEMA_MODE = "legacy"
            return add_income(user_id, source, amount, income_type, income_date)
        raise
    finally:
        cur.close()
        conn.close()

def get_incomes(user_id):
    return _exec(
        "SELECT * FROM INCOME WHERE user_id=:1 ORDER BY income_date DESC",
        (user_id,), fetch="all"
    )

def delete_income(income_id):
    _exec("DELETE FROM INCOME WHERE income_id=:1", (income_id,))

# ── EXPENSES (NEW LEDGER SCHEMA) ──────────────────────────────────────────────
def add_expense(user_id: int, category: str, amount: float,
                expense_date: str, note: str = "") -> int:
    # If user is on legacy schema, write into EXPENSE_ENTRIES instead.
    if _detect_expenses_schema_mode() == "legacy":
        conn = get_connection()
        cur = conn.cursor()
        try:
            try:
                eid = _next_id(cur, "EXPENSE_ENTRIES", "expense_entry_id")
            except oracledb.DatabaseError as e:
                if "ORA-00942" in str(e):
                    _ensure_expense_entries_table()
                    eid = _next_id(cur, "EXPENSE_ENTRIES", "expense_entry_id")
                else:
                    raise
            cur.execute(
                """INSERT INTO EXPENSE_ENTRIES(
                     expense_entry_id, user_id, category, amount, expense_date, note
                   ) VALUES(:1,:2,:3,:4,TO_DATE(:5,'YYYY-MM-DD'),:6)""",
                (eid, user_id, category, amount, expense_date, note or "")
            )
            conn.commit()
            return int(eid)
        finally:
            cur.close()
            conn.close()

    conn = get_connection()
    cur = conn.cursor()
    try:
        out_id = cur.var(oracledb.NUMBER)
        cur.execute(
            """INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
               VALUES(:1,:2,:3,TO_DATE(:4,'YYYY-MM-DD'),:5)
               RETURNING expense_id INTO :6""",
            (user_id, category, amount, expense_date, note or "", out_id)
        )
        conn.commit()
        return int(out_id.getvalue())
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            _ensure_expenses_table()
            _reset_expenses_schema_cache()
            return add_expense(user_id, category, amount, expense_date, note)
        if "ORA-00904" in str(e) and "AMOUNT" in str(e).upper():
            # Table exists but is legacy schema; switch modes and retry via EXPENSE_ENTRIES.
            _reset_expenses_schema_cache()
            return add_expense(user_id, category, amount, expense_date, note)
        raise
    finally:
        cur.close()
        conn.close()

def get_expenses(user_id: int):
    if _detect_expenses_schema_mode() == "legacy":
        try:
            return _exec(
                """SELECT expense_entry_id AS expense_id, category, amount, expense_date, note
                   FROM EXPENSE_ENTRIES
                   WHERE user_id=:1
                   ORDER BY expense_date DESC, expense_entry_id DESC""",
                (user_id,), fetch="all"
            )
        except oracledb.DatabaseError as e:
            if "ORA-00942" in str(e):
                return []
            raise

    try:
        return _exec(
            """SELECT expense_id, category, amount, expense_date, note
               FROM EXPENSES
               WHERE user_id=:1
               ORDER BY expense_date DESC, expense_id DESC""",
            (user_id,), fetch="all"
        )
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            return []
        if "ORA-00904" in str(e) and "AMOUNT" in str(e).upper():
            _reset_expenses_schema_cache()
            return get_expenses(user_id)
        raise

def delete_expense(expense_id: int):
    try:
        if _detect_expenses_schema_mode() == "legacy":
            _exec("DELETE FROM EXPENSE_ENTRIES WHERE expense_entry_id=:1", (expense_id,))
        else:
            _exec("DELETE FROM EXPENSES WHERE expense_id=:1", (expense_id,))
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            return
        raise

# ── INVESTMENTS ───────────────────────────────────────────────────────────────
def add_investment(user_id, instrument_type, instrument_id, amount,
                   invest_date, current_value, status):
    conn = get_connection()
    cur  = conn.cursor()
    try:
        iid = _next_id(cur, "INVESTMENT", "invest_id")
        cur.execute(
            """INSERT INTO INVESTMENT VALUES(:1,:2,:3,:4,:5,
               TO_DATE(:6,'YYYY-MM-DD'),:7,:8)""",
            (iid, user_id, instrument_type, instrument_id, amount,
             invest_date, current_value, status)
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

def get_investments(user_id):
    return _exec(
        "SELECT * FROM INVESTMENT WHERE user_id=:1 ORDER BY invest_date DESC",
        (user_id,), fetch="all"
    )

def update_investment_value(invest_id, current_value, status):
    _exec(
        "UPDATE INVESTMENT SET current_value=:1,status=:2 WHERE invest_id=:3",
        (current_value, status, invest_id)
    )

def delete_investment(invest_id):
    _exec("DELETE FROM INVESTMENT WHERE invest_id=:1", (invest_id,))

# ── PORTFOLIO ─────────────────────────────────────────────────────────────────
def get_portfolios(user_id):
    return _exec("SELECT * FROM PORTFOLIO WHERE user_id=:1", (user_id,), fetch="all")

def add_portfolio(user_id, name, total_value):
    conn = get_connection()
    cur  = conn.cursor()
    try:
        pid = _next_id(cur, "PORTFOLIO", "portfolio_id")
        cur.execute(
            "INSERT INTO PORTFOLIO VALUES(:1,:2,:3,:4)",
            (pid, name, total_value, user_id)
        )
        conn.commit()
        return pid
    finally:
        cur.close()
        conn.close()

def get_portfolio_splits(portfolio_id):
    return _exec(
        "SELECT * FROM PORTFOLIO_ASSET_SPLIT WHERE portfolio_id=:1",
        (portfolio_id,), fetch="all"
    )

def add_portfolio_split(portfolio_id, asset_type, percentage):
    conn = get_connection()
    cur  = conn.cursor()
    try:
        sid = _next_id(cur, "PORTFOLIO_ASSET_SPLIT", "asset_split_id")
        cur.execute(
            "INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(:1,:2,:3,:4)",
            (sid, portfolio_id, asset_type, percentage)
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

# ── STOCKS ────────────────────────────────────────────────────────────────────
def get_all_stocks():
    return _exec("SELECT * FROM STOCK ORDER BY stock_name", fetch="all")

def search_stocks(query):
    return _exec(
        "SELECT * FROM STOCK WHERE UPPER(stock_name) LIKE UPPER(:1)",
        (f"%{query}%",), fetch="all"
    )

def get_stock(stock_id):
    return _exec("SELECT * FROM STOCK WHERE stock_id=:1", (stock_id,), fetch="one")

# ── MUTUAL FUNDS ──────────────────────────────────────────────────────────────
def get_all_mf():
    return _exec("SELECT * FROM MUTUAL_FUND ORDER BY fund_name", fetch="all")

def search_mf(query):
    return _exec(
        "SELECT * FROM MUTUAL_FUND WHERE UPPER(fund_name) LIKE UPPER(:1)",
        (f"%{query}%",), fetch="all"
    )

# ── FD ────────────────────────────────────────────────────────────────────────
def get_all_fd():
    return _exec("SELECT * FROM FD ORDER BY interest_rate DESC", fetch="all")

# ── BONDS ─────────────────────────────────────────────────────────────────────
def get_all_bonds():
    return _exec("SELECT * FROM BOND ORDER BY interest_rate DESC", fetch="all")

# ── COMMODITIES ───────────────────────────────────────────────────────────────
def get_all_commodities():
    return _exec("SELECT * FROM COMMODITY ORDER BY com_name", fetch="all")

# ── GOALS ─────────────────────────────────────────────────────────────────────
def add_goal(user_id, goal_amt, duration, saved_type, label, expected_return):
    conn = get_connection()
    cur  = conn.cursor()
    try:
        gid = _next_id(cur, "GOAL", "goal_id")
        cur.execute(
            "INSERT INTO GOAL VALUES(:1,:2,:3,:4,:5,:6,:7)",
            (gid, goal_amt, duration, saved_type, label, expected_return, user_id)
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

def get_goals(user_id):
    return _exec("SELECT * FROM GOAL WHERE user_id=:1", (user_id,), fetch="all")

def delete_goal(goal_id):
    _exec("DELETE FROM GOAL WHERE goal_id=:1", (goal_id,))

# ── TRANSACTIONS ──────────────────────────────────────────────────────────────
def add_transaction(user_id, tx_type, broker, tx_date, qty, price):
    conn = get_connection()
    cur  = conn.cursor()
    try:
        tid = _next_id(cur, "TRANSACTIONS", "transaction_id")
        cur.execute(
            """INSERT INTO TRANSACTIONS VALUES(:1,:2,:3,
               TO_DATE(:4,'YYYY-MM-DD'),:5,:6,:7)""",
            (tid, tx_type, broker, tx_date, qty, price, user_id)
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

def get_transactions(user_id):
    return _exec(
        "SELECT * FROM TRANSACTIONS WHERE user_id=:1 ORDER BY transaction_date DESC",
        (user_id,), fetch="all"
    )

# ── OHLC ─────────────────────────────────────────────────────────────────────
def get_ohlc_data(stock_id, limit=60):
    return _exec(
        """SELECT * FROM OHLC_DATA WHERE stock_id=:1
           ORDER BY trade_date DESC FETCH FIRST :2 ROWS ONLY""",
        (stock_id, limit), fetch="all"
    )

def insert_ohlc(stock_id, trade_date, open_p, high_p, low_p, close_p, volume):
    conn = get_connection()
    cur  = conn.cursor()
    try:
        oid = _next_id(cur, "OHLC_DATA", "ohlc_id")
        cur.execute(
            """INSERT INTO OHLC_DATA VALUES(:1,:2,TO_DATE(:3,'YYYY-MM-DD'),
               :4,:5,:6,:7,:8)""",
            (oid, stock_id, trade_date, open_p, high_p, low_p, close_p, volume)
        )
        conn.commit()
    finally:
        cur.close()
        conn.close()

# ── CANDLESTICK PATTERNS ──────────────────────────────────────────────────────
def get_candlestick_patterns():
    return _exec("SELECT * FROM CANDLESTICK_PATTERN ORDER BY pattern_name", fetch="all")

# ── CHART PATTERNS ────────────────────────────────────────────────────────────
def get_chart_patterns():
    return _exec("SELECT * FROM CHART_PATTERN ORDER BY pattern_name", fetch="all")

# ── FINANCIAL SUMMARY ─────────────────────────────────────────────────────────
def get_monthly_income_summary(user_id):
    return _exec(
        """SELECT TO_CHAR(income_date,'YYYY-MM') AS month, SUM(amount) AS total
           FROM INCOME WHERE user_id=:1
           GROUP BY TO_CHAR(income_date,'YYYY-MM')
           ORDER BY month""",
        (user_id,), fetch="all"
    )

def get_monthly_expense_summary(user_id):
    """Get expenses grouped by month (from whichever expense schema exists)."""
    try:
        if _detect_expenses_schema_mode() == "legacy":
            return _exec(
                """SELECT TO_CHAR(expense_date,'YYYY-MM') AS month, SUM(amount) AS total
                   FROM EXPENSE_ENTRIES WHERE user_id=:1
                   GROUP BY TO_CHAR(expense_date,'YYYY-MM')
                   ORDER BY month""",
                (user_id,), fetch="all"
            )
        else:
            return _exec(
                """SELECT TO_CHAR(expense_date,'YYYY-MM') AS month, SUM(amount) AS total
                   FROM EXPENSES WHERE user_id=:1
                   GROUP BY TO_CHAR(expense_date,'YYYY-MM')
                   ORDER BY month""",
                (user_id,), fetch="all"
            )
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            return []
        if "ORA-00904" in str(e) and "AMOUNT" in str(e).upper():
            _reset_expenses_schema_cache()
            return get_monthly_expense_summary(user_id)
        raise

def get_total_income(user_id):
    r = _exec("SELECT NVL(SUM(amount),0) AS t FROM INCOME WHERE user_id=:1",
              (user_id,), fetch="one")
    return r["t"] if r else 0

def get_total_expense_categories(user_id):
    """Deprecated: kept for compatibility with older code paths."""
    return 0

def get_total_expense(user_id):
    """Total expenses. Works on both corrected and legacy schemas."""
    try:
        if _detect_expenses_schema_mode() == "legacy":
            # Legacy: fixed monthly EXPENSES row + dated EXPENSE_ENTRIES
            fixed = _exec(
                """SELECT NVL(SUM(hra+da+utilities+insurance+entertainment+extra_expense),0) AS t
                   FROM EXPENSES WHERE user_id=:1""",
                (user_id,), fetch="one"
            )
            entry = _exec(
                "SELECT NVL(SUM(amount),0) AS t FROM EXPENSE_ENTRIES WHERE user_id=:1",
                (user_id,), fetch="one"
            )
            return float((fixed or {}).get("t") or 0) + float((entry or {}).get("t") or 0)

        r = _exec(
            "SELECT NVL(SUM(amount),0) AS t FROM EXPENSES WHERE user_id=:1",
            (user_id,), fetch="one"
        )
        return float(r["t"]) if r else 0.0
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            return 0
        if "ORA-00904" in str(e) and "AMOUNT" in str(e).upper():
            _reset_expenses_schema_cache()
            return get_total_expense(user_id)
        raise

def get_total_invested(user_id):
    r = _exec(
        "SELECT NVL(SUM(investment_amt),0) AS t FROM INVESTMENT WHERE user_id=:1",
        (user_id,), fetch="one"
    )
    return r["t"] if r else 0

def get_total_current_value(user_id):
    r = _exec(
        "SELECT NVL(SUM(current_value),0) AS t FROM INVESTMENT WHERE user_id=:1",
        (user_id,), fetch="one"
    )
    return r["t"] if r else 0

def get_investment_by_type(user_id):
    return _exec(
        """SELECT instrument_type, SUM(current_value) AS val
           FROM INVESTMENT WHERE user_id=:1
           GROUP BY instrument_type""",
        (user_id,), fetch="all"
    )

def has_insurance(user_id):
    # With the corrected schema, insurance is an expense category in the ledger.
    try:
        if _detect_expenses_schema_mode() == "legacy":
            r = _exec(
                "SELECT NVL(insurance,0) AS ins FROM EXPENSES WHERE user_id=:1",
                (user_id,), fetch="one"
            )
            return r and float(r.get("ins") or 0) > 0

        r = _exec(
            """SELECT NVL(SUM(amount),0) AS ins
               FROM EXPENSES WHERE user_id=:1 AND UPPER(category)='INSURANCE'""",
            (user_id,), fetch="one"
        )
        return r and float(r.get("ins") or 0) > 0
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            return False
        if "ORA-00904" in str(e) and "AMOUNT" in str(e).upper():
            _reset_expenses_schema_cache()
            return has_insurance(user_id)
        raise

# ── SALARY DETAILS ────────────────────────────────────────────────────────────
def upsert_salary_details(user_id: int, basic_salary: float, hra: float, da: float,
                          other_allowance: float, gross_salary: float):
    conn = get_connection()
    cur = conn.cursor()
    try:
        try:
            cur.execute("SELECT salary_id FROM SALARY_DETAILS WHERE user_id=:1", (user_id,))
        except oracledb.DatabaseError as e:
            if "ORA-00942" in str(e):
                _ensure_salary_details_table()
                cur.execute("SELECT salary_id FROM SALARY_DETAILS WHERE user_id=:1", (user_id,))
            else:
                raise

        row = cur.fetchone()
        if row:
            cur.execute(
                """UPDATE SALARY_DETAILS
                   SET basic_salary=:1, hra=:2, da=:3, other_allowance=:4, gross_salary=:5
                   WHERE user_id=:6""",
                (basic_salary, hra, da, other_allowance, gross_salary, user_id)
            )
        else:
            cur.execute(
                """INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary)
                   VALUES(:1,:2,:3,:4,:5,:6)""",
                (user_id, basic_salary, hra, da, other_allowance, gross_salary)
            )
        conn.commit()
    finally:
        cur.close()
        conn.close()

def get_salary_details(user_id: int):
    try:
        return _exec("SELECT * FROM SALARY_DETAILS WHERE user_id=:1", (user_id,), fetch="one")
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            return None
        raise

# ── TAX CALCULATION ───────────────────────────────────────────────────────────
def add_tax_calculation(user_id: int, taxable_income: float, income_tax: float,
                        cess: float, total_tax: float, created_at: str):
    conn = get_connection()
    cur = conn.cursor()
    try:
        try:
            out_id = cur.var(oracledb.NUMBER)
            cur.execute(
                """INSERT INTO TAX_CALCULATION(
                     user_id,taxable_income,income_tax,cess,total_tax,created_at
                   ) VALUES(:1,:2,:3,:4,:5,TO_DATE(:6,'YYYY-MM-DD'))
                   RETURNING calc_id INTO :7""",
                (user_id, taxable_income, income_tax, cess, total_tax, created_at, out_id)
            )
            conn.commit()
            val = out_id.getvalue()
            # oracledb can return scalars or 1-item lists depending on driver/version
            if isinstance(val, list):
                val = val[0] if val else None
            return int(val) if val is not None else 0
        except oracledb.DatabaseError as e:
            if "ORA-00942" in str(e):
                _ensure_tax_calculation_table()
                return add_tax_calculation(user_id, taxable_income, income_tax, cess, total_tax, created_at)
            raise
    finally:
        cur.close()
        conn.close()

def get_latest_tax_calculation(user_id: int):
    try:
        return _exec(
            """SELECT * FROM TAX_CALCULATION
               WHERE user_id=:1
               ORDER BY created_at DESC, calc_id DESC
               FETCH FIRST 1 ROWS ONLY""",
            (user_id,), fetch="one"
        )
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            return None
        raise

def add_tax_calculation_details(calc_id: int, user_id: int, fy: str, regime: str,
                               gross_salary: float, standard_deduction: float,
                               basic_plus_da: float, hra_received: float, rent_paid: float,
                               is_metro: int, hra_exempt: float,
                               deduction_80c: float, deduction_80d: float,
                               deduction_nps_80ccd1b: float, other_deductions: float,
                               taxable_income: float, tax_before_rebate: float,
                               rebate_87a: float, tax_after_rebate: float,
                               cess: float, total_tax: float, created_at: str):
    conn = get_connection()
    cur = conn.cursor()
    try:
        try:
            out_id = cur.var(oracledb.NUMBER)
            cur.execute(
                """INSERT INTO TAX_CALCULATION_DETAILS(
                     calc_id,user_id,fy,regime,gross_salary,standard_deduction,
                     basic_plus_da,hra_received,rent_paid,is_metro,hra_exempt,
                     deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,
                     taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,
                     cess,total_tax,created_at
                   ) VALUES(
                     :1,:2,:3,:4,:5,:6,
                     :7,:8,:9,:10,:11,
                     :12,:13,:14,:15,
                     :16,:17,:18,:19,
                     :20,:21,TO_DATE(:22,'YYYY-MM-DD')
                   )
                   RETURNING detail_id INTO :23""",
                (calc_id, user_id, fy, regime, gross_salary, standard_deduction,
                 basic_plus_da, hra_received, rent_paid, is_metro, hra_exempt,
                 deduction_80c, deduction_80d, deduction_nps_80ccd1b, other_deductions,
                 taxable_income, tax_before_rebate, rebate_87a, tax_after_rebate,
                 cess, total_tax, created_at, out_id)
            )
            conn.commit()
            val = out_id.getvalue()
            if isinstance(val, list):
                val = val[0] if val else None
            return int(val) if val is not None else 0
        except oracledb.DatabaseError as e:
            if "ORA-00942" in str(e):
                _ensure_tax_calculation_table()
                _ensure_tax_calculation_details_table()
                return add_tax_calculation_details(
                    calc_id, user_id, fy, regime, gross_salary, standard_deduction,
                    basic_plus_da, hra_received, rent_paid, is_metro, hra_exempt,
                    deduction_80c, deduction_80d, deduction_nps_80ccd1b, other_deductions,
                    taxable_income, tax_before_rebate, rebate_87a, tax_after_rebate,
                    cess, total_tax, created_at
                )
            raise
    finally:
        cur.close()
        conn.close()

def get_latest_tax_calculation_details(user_id: int):
    try:
        return _exec(
            """SELECT * FROM TAX_CALCULATION_DETAILS
               WHERE user_id=:1
               ORDER BY created_at DESC, detail_id DESC
               FETCH FIRST 1 ROWS ONLY""",
            (user_id,), fetch="one"
        )
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            return None
        raise

# ── USER PROFILE ──────────────────────────────────────────────────────────────
def upsert_user_profile(user_id: int, pan_no: str = "", aadhaar_no: str = "",
                        employer_name: str = "", designation: str = "",
                        address_line1: str = "", address_line2: str = "",
                        city: str = "", state: str = "", pincode: str = ""):
    conn = get_connection()
    cur = conn.cursor()
    try:
        try:
            cur.execute("SELECT user_id FROM USER_PROFILE WHERE user_id=:1", (user_id,))
        except oracledb.DatabaseError as e:
            if "ORA-00942" in str(e):
                _ensure_user_profile_table()
                cur.execute("SELECT user_id FROM USER_PROFILE WHERE user_id=:1", (user_id,))
            else:
                raise

        row = cur.fetchone()
        if row:
            cur.execute(
                """UPDATE USER_PROFILE
                   SET pan_no=:1,aadhaar_no=:2,employer_name=:3,designation=:4,
                       address_line1=:5,address_line2=:6,city=:7,state=:8,pincode=:9,
                       updated_at=SYSDATE
                   WHERE user_id=:10""",
                (pan_no, aadhaar_no, employer_name, designation,
                 address_line1, address_line2, city, state, pincode, user_id)
            )
        else:
            cur.execute(
                """INSERT INTO USER_PROFILE(
                     user_id,pan_no,aadhaar_no,employer_name,designation,
                     address_line1,address_line2,city,state,pincode,created_at,updated_at
                   ) VALUES(:1,:2,:3,:4,:5,:6,:7,:8,:9,:10,SYSDATE,SYSDATE)""",
                (user_id, pan_no, aadhaar_no, employer_name, designation,
                 address_line1, address_line2, city, state, pincode)
            )
        conn.commit()
    finally:
        cur.close()
        conn.close()

def get_user_profile(user_id: int):
    try:
        return _exec("SELECT * FROM USER_PROFILE WHERE user_id=:1", (user_id,), fetch="one")
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            return None
        raise

def get_monthly_expense_by_category(user_id: int):
    """
    Returns rows: {month, category, total}
    Works for both corrected (EXPENSES) and legacy (EXPENSE_ENTRIES) schemas.
    """
    try:
        if _detect_expenses_schema_mode() == "legacy":
            return _exec(
                """SELECT TO_CHAR(expense_date,'YYYY-MM') AS month,
                          category,
                          SUM(amount) AS total
                   FROM EXPENSE_ENTRIES
                   WHERE user_id=:1
                   GROUP BY TO_CHAR(expense_date,'YYYY-MM'), category
                   ORDER BY month""",
                (user_id,), fetch="all"
            )
        return _exec(
            """SELECT TO_CHAR(expense_date,'YYYY-MM') AS month,
                      category,
                      SUM(amount) AS total
               FROM EXPENSES
               WHERE user_id=:1
               GROUP BY TO_CHAR(expense_date,'YYYY-MM'), category
               ORDER BY month""",
            (user_id,), fetch="all"
        )
    except oracledb.DatabaseError as e:
        if "ORA-00942" in str(e):
            return []
        if "ORA-00904" in str(e) and "AMOUNT" in str(e).upper():
            _reset_expenses_schema_cache()
            return get_monthly_expense_by_category(user_id)
        raise
