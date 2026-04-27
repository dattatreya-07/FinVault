
BEGIN
  FOR t IN (
    SELECT table_name FROM user_tables
    WHERE table_name IN (
      'FINANCIAL_SCORE','OHLC_DATA','CANDLESTICK_PATTERN','CHART_PATTERN',
      'PORTFOLIO_ASSET_SPLIT','TRANSACTIONS','INVESTMENT','GOAL','INCOME',
      'TAX_CALCULATION_DETAILS','USER_PROFILE','TAX_CALCULATION','SALARY_DETAILS',
      'EXPENSE_ENTRIES','EXPENSES','PORTFOLIO','FD','STOCK','MUTUAL_FUND','COMMODITY','BOND','USERS'
    )
  ) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS';
  END LOOP;
END;
/


CREATE TABLE USERS (
  user_id    NUMBER PRIMARY KEY,
  user_name  VARCHAR2(100) NOT NULL,
  dob        DATE,
  phone_num  VARCHAR2(15),
  email      VARCHAR2(100) UNIQUE,
  city       VARCHAR2(50),
  pincode    VARCHAR2(10),
  street     VARCHAR2(100),
  door_no    VARCHAR2(10),
  password   VARCHAR2(100)
);

-- USER PROFILE (NEW)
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
);

-- EXPENSES (corrected)
CREATE TABLE EXPENSES (
  expense_id   NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id      NUMBER,
  category     VARCHAR2(50),
  amount       NUMBER,
  expense_date DATE,
  note         VARCHAR2(250),
  FOREIGN KEY (user_id) REFERENCES USERS(user_id)
);

-- SALARY DETAILS (NEW)
CREATE TABLE SALARY_DETAILS (
  salary_id       NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id         NUMBER,
  basic_salary    NUMBER,
  hra             NUMBER,
  da              NUMBER,
  other_allowance NUMBER,
  gross_salary    NUMBER,
  FOREIGN KEY (user_id) REFERENCES USERS(user_id)
);

CREATE TABLE PORTFOLIO (
  portfolio_id   NUMBER PRIMARY KEY,
  portfolio_name VARCHAR2(100),
  total_value    NUMBER,
  user_id        NUMBER,
  FOREIGN KEY (user_id) REFERENCES USERS(user_id)
);

CREATE TABLE FD (
  fd_id             NUMBER PRIMARY KEY,
  bank_name         VARCHAR2(100),
  interest_rate     NUMBER,
  tenure_month      NUMBER,
  maturity_date     DATE,
  maturity_amount   NUMBER,
  premature_penalty NUMBER,
  min_invest        NUMBER
);

CREATE TABLE STOCK (
  stock_id       NUMBER PRIMARY KEY,
  stock_name     VARCHAR2(100),
  stock_type     VARCHAR2(50),
  stock_market   VARCHAR2(50),
  unit_price     NUMBER,
  return_percent NUMBER,
  risk_level     VARCHAR2(20),
  min_invest     NUMBER
);

CREATE TABLE MUTUAL_FUND (
  mf_id          NUMBER PRIMARY KEY,
  fund_name      VARCHAR2(100),
  nav            NUMBER,
  lock_in_period NUMBER,
  min_invest     NUMBER,
  return_percent NUMBER,
  risk_level     VARCHAR2(20)
);

CREATE TABLE COMMODITY (
  commodity_id   NUMBER PRIMARY KEY,
  com_name       VARCHAR2(100),
  com_type       VARCHAR2(50),
  risk_level     VARCHAR2(20),
  market_price   NUMBER,
  return_percent NUMBER,
  min_invest     NUMBER,
  platform       VARCHAR2(50)
);

CREATE TABLE BOND (
  bond_id       NUMBER PRIMARY KEY,
  bond_name     VARCHAR2(100),
  interest_rate NUMBER,
  maturity_date DATE,
  face_value    NUMBER,
  risk_level    VARCHAR2(20),
  min_invest    NUMBER
);

CREATE TABLE INVESTMENT (
  invest_id       NUMBER PRIMARY KEY,
  user_id         NUMBER,
  instrument_type VARCHAR2(20),
  instrument_id   NUMBER,
  investment_amt  NUMBER,
  invest_date     DATE,
  current_value   NUMBER,
  status          VARCHAR2(20),
  FOREIGN KEY (user_id) REFERENCES USERS(user_id)
);

--CREATE TABLE TRANSACTIONS (
  --transaction_id   NUMBER PRIMARY KEY,
  --transaction_type VARCHAR2(20),
  --broker_name      VARCHAR2(100),
  --transaction_date DATE,
  --quantity         NUMBER,
  --price            NUMBER,
  --user_id          NUMBER,
  --FOREIGN KEY (user_id) REFERENCES USERS(user_id)
--);

CREATE TABLE GOAL (
  goal_id         NUMBER PRIMARY KEY,
  goal_amt        NUMBER,
  duration        NUMBER,
  saved_type      VARCHAR2(50),
  label           VARCHAR2(100),
  expected_return NUMBER,
  user_id         NUMBER,
  FOREIGN KEY (user_id) REFERENCES USERS(user_id)
);

CREATE TABLE INCOME (
  income_id   NUMBER PRIMARY KEY,
  source      VARCHAR2(100),
  amount      NUMBER,
  income_type VARCHAR2(50),
  income_date DATE,
  user_id     NUMBER,
  FOREIGN KEY (user_id) REFERENCES USERS(user_id)
);

-- TAX CALCULATION (NEW)
CREATE TABLE TAX_CALCULATION (
  calc_id        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id        NUMBER,
  taxable_income NUMBER,
  income_tax     NUMBER,
  cess           NUMBER,
  total_tax      NUMBER,
  created_at     DATE
);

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
);

CREATE TABLE PORTFOLIO_ASSET_SPLIT (
  asset_split_id NUMBER PRIMARY KEY,
  portfolio_id   NUMBER,
  asset_type     VARCHAR2(50),
  percentage     NUMBER,
  FOREIGN KEY (portfolio_id) REFERENCES PORTFOLIO(portfolio_id)
);

CREATE TABLE OHLC_DATA (
  ohlc_id     NUMBER PRIMARY KEY,
  stock_id    NUMBER,
  trade_date  DATE NOT NULL,
  open_price  NUMBER,
  high_price  NUMBER,
  low_price   NUMBER,
  close_price NUMBER,
  volume      NUMBER,
  FOREIGN KEY (stock_id) REFERENCES STOCK(stock_id)
);

CREATE TABLE CANDLESTICK_PATTERN (
  pattern_id     NUMBER PRIMARY KEY,
  pattern_name   VARCHAR2(100),
  pattern_type   VARCHAR2(20),
  description    VARCHAR2(500),
  interpretation VARCHAR2(500),
  image_path     VARCHAR2(200)
);

CREATE TABLE CHART_PATTERN (
  cp_id          NUMBER PRIMARY KEY,
  pattern_name   VARCHAR2(100),
  pattern_type   VARCHAR2(20),
  description    VARCHAR2(500),
  interpretation VARCHAR2(500),
  image_path     VARCHAR2(200)
);

CREATE TABLE FINANCIAL_SCORE (
  score_id      NUMBER PRIMARY KEY,
  user_id       NUMBER,
  score         NUMBER,
  savings_score NUMBER,
  invest_score  NUMBER,
  divers_score  NUMBER,
  expense_score NUMBER,
  calc_date     DATE,
  FOREIGN KEY (user_id) REFERENCES USERS(user_id)
);

INSERT INTO USERS VALUES(10,'Arjun Sharma',   TO_DATE('1992-05-14','YYYY-MM-DD'),'9876543210','arjun@mail.com',   'Chennai',    '600001','Anna Salai',    '12A','1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(11,'Priya Nair',     TO_DATE('1995-08-22','YYYY-MM-DD'),'9123456789','priya@mail.com',   'Bangalore',  '560001','MG Road',       '5B', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(12,'Ravi Kumar',     TO_DATE('1988-11-03','YYYY-MM-DD'),'9988776655','ravi@mail.com',    'Mumbai',     '400001','Marine Drive',  '8C', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(13,'Sneha Rao',      TO_DATE('1997-02-17','YYYY-MM-DD'),'9000112233','sneha@mail.com',   'Hyderabad',  '500001','Banjara Hills', '22', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(14,'Karthik Menon',  TO_DATE('1990-07-09','YYYY-MM-DD'),'9112233445','karthik@mail.com', 'Kochi',      '682001','MG Road',       '3A', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(15,'Divya Iyer',     TO_DATE('1993-12-30','YYYY-MM-DD'),'9445566778','divya@mail.com',   'Chennai',    '600018','T Nagar',       '7',  '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(16,'Arun Patel',     TO_DATE('1985-04-25','YYYY-MM-DD'),'9334455667','arun@mail.com',    'Ahmedabad',  '380001','CG Road',       '15', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(17,'Meera Joshi',    TO_DATE('1999-09-11','YYYY-MM-DD'),'9667788990','meera@mail.com',   'Pune',       '411001','FC Road',       '9D', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(18,'Suresh Pillai',  TO_DATE('1982-06-06','YYYY-MM-DD'),'9551122334','suresh@mail.com',  'Trivandrum', '695001','Statue Road',   '1',  '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(19,'Lakshmi Devi',   TO_DATE('1994-03-19','YYYY-MM-DD'),'9220033445','lakshmi@mail.com', 'Chennai',    '600010','Mylapore',      '4B', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');

-- ── STOCK ─────────────────────────────────────────────────────────────────────
INSERT INTO STOCK VALUES(10,'Reliance Industries','Large Cap','NSE',2850.50,14.2,'Medium',500);
INSERT INTO STOCK VALUES(11,'TCS',                'Large Cap','NSE',3920.75,12.8,'Low',   1000);
INSERT INTO STOCK VALUES(12,'HDFC Bank',          'Large Cap','NSE',1685.30,11.5,'Low',   500);
INSERT INTO STOCK VALUES(13,'Infosys',            'Large Cap','NSE',1540.60,13.1,'Low',   500);
INSERT INTO STOCK VALUES(14,'ICICI Bank',         'Large Cap','NSE',1120.40,15.3,'Medium',500);
INSERT INTO STOCK VALUES(15,'Kotak Mahindra Bank','Large Cap','NSE',1780.20,10.9,'Low',   1000);
INSERT INTO STOCK VALUES(16,'Wipro',              'Mid Cap',  'NSE', 455.80, 9.4,'Medium',500);
INSERT INTO STOCK VALUES(17,'Bajaj Finance',      'Large Cap','NSE',7250.00,18.6,'Medium',1000);
INSERT INTO STOCK VALUES(18,'Asian Paints',       'Large Cap','NSE',2890.50,11.2,'Low',   500);
INSERT INTO STOCK VALUES(19,'Nifty 50 ETF',       'ETF',      'NSE', 235.60,12.5,'Low',   100);

-- ── MUTUAL_FUND ───────────────────────────────────────────────────────────────
INSERT INTO MUTUAL_FUND VALUES(10,'Axis Bluechip Fund',              45.23,0,500, 13.5,'Low');
INSERT INTO MUTUAL_FUND VALUES(11,'Mirae Asset Large Cap',           78.90,0,1000,14.2,'Low');
INSERT INTO MUTUAL_FUND VALUES(12,'Parag Parikh Flexi Cap',          55.10,0,1000,16.8,'Medium');
INSERT INTO MUTUAL_FUND VALUES(13,'SBI Small Cap Fund',             120.50,3,500, 22.3,'High');
INSERT INTO MUTUAL_FUND VALUES(14,'HDFC Mid Cap Opportunities',      98.75,0,1000,18.6,'Medium');
INSERT INTO MUTUAL_FUND VALUES(15,'ICICI Pru Technology Fund',       95.20,0,100, 19.4,'High');
INSERT INTO MUTUAL_FUND VALUES(16,'Kotak Emerging Equity',           68.40,0,500, 17.9,'Medium');
INSERT INTO MUTUAL_FUND VALUES(17,'Nippon India Liquid Fund',      3200.50,0,1000, 6.2,'Low');
INSERT INTO MUTUAL_FUND VALUES(18,'UTI Nifty 50 Index Fund',        112.30,0,500, 12.4,'Low');
INSERT INTO MUTUAL_FUND VALUES(19,'Canara Robeco Equity Tax Saver',  89.60,3,500, 15.1,'Medium');

-- ── FD ───────────────────────────────────────────────────────────────────────
INSERT INTO FD VALUES(10,'SBI',           7.10,12,TO_DATE('2026-01-15','YYYY-MM-DD'),107500,1.00,10000);
INSERT INTO FD VALUES(11,'HDFC Bank',     7.25,24,TO_DATE('2027-01-15','YYYY-MM-DD'),115050,1.00,10000);
INSERT INTO FD VALUES(12,'ICICI Bank',    7.15,36,TO_DATE('2028-01-15','YYYY-MM-DD'),123456,1.00,10000);
INSERT INTO FD VALUES(13,'Axis Bank',     7.50,12,TO_DATE('2026-02-01','YYYY-MM-DD'),107500,1.00,5000);
INSERT INTO FD VALUES(14,'Kotak Bank',    7.40,24,TO_DATE('2027-02-01','YYYY-MM-DD'),114800,1.00,5000);
INSERT INTO FD VALUES(15,'Bank of Baroda',6.85,12,TO_DATE('2026-03-01','YYYY-MM-DD'),106850,1.00,10000);
INSERT INTO FD VALUES(16,'Punjab National Bank',6.75,24,TO_DATE('2027-03-01','YYYY-MM-DD'),113500,0.50,10000);
INSERT INTO FD VALUES(17,'Union Bank',    6.90,36,TO_DATE('2028-03-01','YYYY-MM-DD'),120000,0.50,10000);
INSERT INTO FD VALUES(18,'Canara Bank',   7.00,12,TO_DATE('2026-04-01','YYYY-MM-DD'),107000,1.00,5000);
INSERT INTO FD VALUES(19,'IndusInd Bank', 7.75,24,TO_DATE('2027-04-01','YYYY-MM-DD'),115500,1.50,10000);

-- ── BOND ──────────────────────────────────────────────────────────────────────
INSERT INTO BOND VALUES(10,'GOI 2030 Bond',       7.26,TO_DATE('2030-01-15','YYYY-MM-DD'),1000,  'Low',   1000);
INSERT INTO BOND VALUES(11,'GOI 2032 Bond',       7.38,TO_DATE('2032-03-20','YYYY-MM-DD'),1000,  'Low',   1000);
INSERT INTO BOND VALUES(12,'REC Bond',            8.05,TO_DATE('2029-06-10','YYYY-MM-DD'),1000,  'Low',   1000);
INSERT INTO BOND VALUES(13,'NHAI Bond',           7.60,TO_DATE('2028-09-15','YYYY-MM-DD'),1000,  'Low',   5000);
INSERT INTO BOND VALUES(14,'HDFC Bond',           8.10,TO_DATE('2027-12-01','YYYY-MM-DD'),1000,  'Low',   5000);
INSERT INTO BOND VALUES(15,'Tata Capital NCD',    9.25,TO_DATE('2026-07-20','YYYY-MM-DD'),1000,  'Medium',10000);
INSERT INTO BOND VALUES(16,'Shriram Finance NCD', 9.75,TO_DATE('2026-11-30','YYYY-MM-DD'),1000,  'Medium',10000);
INSERT INTO BOND VALUES(17,'SBI Perpetual Bond',  7.72,TO_DATE('2099-01-01','YYYY-MM-DD'),1000000,'Low',  100000);
INSERT INTO BOND VALUES(18,'Bajaj Finance NCD',   8.85,TO_DATE('2027-05-15','YYYY-MM-DD'),1000,  'Low',   10000);
INSERT INTO BOND VALUES(19,'Power Finance Corp',  7.95,TO_DATE('2031-02-28','YYYY-MM-DD'),1000,  'Low',   1000);

-- ── COMMODITY ─────────────────────────────────────────────────────────────────
INSERT INTO COMMODITY VALUES(10,'Gold',         'Precious Metal','Low',   72500, 9.5,1000,  'MCX');
INSERT INTO COMMODITY VALUES(11,'Silver',       'Precious Metal','Medium',85500, 8.2,1000,  'MCX');
INSERT INTO COMMODITY VALUES(12,'Crude Oil',    'Energy',        'High',   6800,12.1,5000,  'MCX');
INSERT INTO COMMODITY VALUES(13,'Natural Gas',  'Energy',        'High',    250,15.3,5000,  'MCX');
INSERT INTO COMMODITY VALUES(14,'Copper',       'Base Metal',    'Medium',  820, 7.8,5000,  'MCX');
INSERT INTO COMMODITY VALUES(15,'Digital Gold', 'Digital Asset', 'Low',   72500, 9.5, 100,  'Zerodha Gold');
INSERT INTO COMMODITY VALUES(16,'Digital Silver','Digital Asset','Medium',85500, 8.2, 100,  'Zerodha Gold');
INSERT INTO COMMODITY VALUES(17,'Aluminium',    'Base Metal',    'Medium',  210, 5.4,5000,  'MCX');
INSERT INTO COMMODITY VALUES(18,'Zinc',         'Base Metal',    'Medium',  270, 6.1,5000,  'MCX');
INSERT INTO COMMODITY VALUES(19,'Lead',         'Base Metal',    'Medium',  185, 4.9,5000,  'MCX');

-- ── PORTFOLIO ─────────────────────────────────────────────────────────────────
INSERT INTO PORTFOLIO VALUES(10,'Growth Portfolio',      233000,10);
INSERT INTO PORTFOLIO VALUES(11,'Balanced Portfolio',    136960,11);
INSERT INTO PORTFOLIO VALUES(12,'Conservative Portfolio', 87380,12);
INSERT INTO PORTFOLIO VALUES(13,'Starter Portfolio',      17025,13);
INSERT INTO PORTFOLIO VALUES(14,'Diversified Portfolio',  75650,14);
INSERT INTO PORTFOLIO VALUES(15,'Income Portfolio',       50000,15);
INSERT INTO PORTFOLIO VALUES(16,'Index Portfolio',        30000,16);
INSERT INTO PORTFOLIO VALUES(17,'Equity Heavy',          120000,17);
INSERT INTO PORTFOLIO VALUES(18,'Debt Heavy',             80000,18);
INSERT INTO PORTFOLIO VALUES(19,'Gold Portfolio',         40000,19);

-- ── PORTFOLIO_ASSET_SPLIT ─────────────────────────────────────────────────────
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(10,10,'STOCK',    40);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(11,10,'MF',       35);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(12,10,'FD',       25);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(13,11,'STOCK',    50);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(14,11,'MF',       30);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(15,11,'BOND',     20);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(16,12,'BOND',     50);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(17,12,'FD',       30);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(18,12,'MF',       20);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(19,14,'COMMODITY',25);

-- ── INCOME ────────────────────────────────────────────────────────────────────
INSERT INTO INCOME VALUES(10,'Salary',    75000,'Salary',  TO_DATE('2024-01-01','YYYY-MM-DD'),10);
INSERT INTO INCOME VALUES(11,'Freelance', 20000,'Business',TO_DATE('2024-01-15','YYYY-MM-DD'),10);
INSERT INTO INCOME VALUES(12,'Salary',    90000,'Salary',  TO_DATE('2024-01-01','YYYY-MM-DD'),11);
INSERT INTO INCOME VALUES(13,'Rental',    15000,'Passive', TO_DATE('2024-01-05','YYYY-MM-DD'),11);
INSERT INTO INCOME VALUES(14,'Salary',   120000,'Salary',  TO_DATE('2024-01-01','YYYY-MM-DD'),12);
INSERT INTO INCOME VALUES(15,'Dividends',  5000,'Passive', TO_DATE('2024-01-10','YYYY-MM-DD'),12);
INSERT INTO INCOME VALUES(16,'Salary',    60000,'Salary',  TO_DATE('2024-02-01','YYYY-MM-DD'),13);
INSERT INTO INCOME VALUES(17,'Salary',    85000,'Salary',  TO_DATE('2024-02-01','YYYY-MM-DD'),14);
INSERT INTO INCOME VALUES(18,'Consulting',30000,'Business',TO_DATE('2024-02-10','YYYY-MM-DD'),14);
INSERT INTO INCOME VALUES(19,'Salary',    70000,'Salary',  TO_DATE('2024-02-01','YYYY-MM-DD'),15);

-- ── EXPENSES ──────────────────────────────────────────────────────────────────
INSERT INTO EXPENSES(user_id,category,amount,expense_date,note) VALUES(10,'Utilities',650,TO_DATE('2024-01-03','YYYY-MM-DD'),'Electricity bill');
INSERT INTO EXPENSES(user_id,category,amount,expense_date,note) VALUES(10,'Entertainment',450,TO_DATE('2024-01-06','YYYY-MM-DD'),'Movie');
INSERT INTO EXPENSES(user_id,category,amount,expense_date,note) VALUES(11,'Insurance',1200,TO_DATE('2024-01-08','YYYY-MM-DD'),'Health premium');
INSERT INTO EXPENSES(user_id,category,amount,expense_date,note) VALUES(12,'Rent',18000,TO_DATE('2024-01-01','YYYY-MM-DD'),'House rent');
INSERT INTO EXPENSES(user_id,category,amount,expense_date,note) VALUES(13,'Other',900,TO_DATE('2024-02-10','YYYY-MM-DD'),'Misc');
INSERT INTO EXPENSES(user_id,category,amount,expense_date,note) VALUES(14,'Utilities',520,TO_DATE('2024-02-12','YYYY-MM-DD'),'Internet');
INSERT INTO EXPENSES(user_id,category,amount,expense_date,note) VALUES(15,'Entertainment',300,TO_DATE('2024-02-14','YYYY-MM-DD'),'Dining');
INSERT INTO EXPENSES(user_id,category,amount,expense_date,note) VALUES(16,'Transport',750,TO_DATE('2024-03-02','YYYY-MM-DD'),'Commute');
INSERT INTO EXPENSES(user_id,category,amount,expense_date,note) VALUES(17,'Groceries',250,TO_DATE('2024-03-05','YYYY-MM-DD'),'Snacks');
INSERT INTO EXPENSES(user_id,category,amount,expense_date,note) VALUES(18,'Insurance',2000,TO_DATE('2024-03-09','YYYY-MM-DD'),'Vehicle premium');

-- ── INVESTMENT ────────────────────────────────────────────────────────────────
INSERT INTO INVESTMENT VALUES(10,10,'STOCK',    10, 50000,TO_DATE('2023-01-10','YYYY-MM-DD'), 58000,'Active');
INSERT INTO INVESTMENT VALUES(11,10,'MF',       12, 25000,TO_DATE('2023-03-01','YYYY-MM-DD'), 29500,'Active');
INSERT INTO INVESTMENT VALUES(12,10,'FD',       10,100000,TO_DATE('2023-06-01','YYYY-MM-DD'),107500,'Active');
INSERT INTO INVESTMENT VALUES(13,11,'STOCK',    11, 80000,TO_DATE('2023-02-15','YYYY-MM-DD'), 92000,'Active');
INSERT INTO INVESTMENT VALUES(14,11,'MF',       18, 40000,TO_DATE('2023-04-01','YYYY-MM-DD'), 44960,'Active');
INSERT INTO INVESTMENT VALUES(15,12,'BOND',     10, 50000,TO_DATE('2022-12-01','YYYY-MM-DD'), 53630,'Active');
INSERT INTO INVESTMENT VALUES(16,12,'STOCK',    19, 30000,TO_DATE('2023-05-01','YYYY-MM-DD'), 33750,'Active');
INSERT INTO INVESTMENT VALUES(17,13,'MF',       10, 15000,TO_DATE('2023-07-01','YYYY-MM-DD'), 17025,'Active');
INSERT INTO INVESTMENT VALUES(18,14,'COMMODITY',10, 20000,TO_DATE('2023-08-01','YYYY-MM-DD'), 21900,'Active');
INSERT INTO INVESTMENT VALUES(19,14,'FD',       13, 50000,TO_DATE('2023-09-01','YYYY-MM-DD'), 53750,'Active');

-- ── TRANSACTIONS ──────────────────────────────────────────────────────────────
INSERT INTO TRANSACTIONS VALUES(10,'BUY', 'Zerodha',    TO_DATE('2023-01-10','YYYY-MM-DD'),17,  2800.00,10);
INSERT INTO TRANSACTIONS VALUES(11,'BUY', 'Zerodha',    TO_DATE('2023-02-15','YYYY-MM-DD'),20,  3850.00,11);
INSERT INTO TRANSACTIONS VALUES(12,'SELL','Zerodha',    TO_DATE('2023-06-20','YYYY-MM-DD'), 5,  2950.00,10);
INSERT INTO TRANSACTIONS VALUES(13,'BUY', 'Groww',      TO_DATE('2023-03-01','YYYY-MM-DD'),100,  250.00,10);
INSERT INTO TRANSACTIONS VALUES(14,'BUY', 'Groww',      TO_DATE('2023-04-01','YYYY-MM-DD'),355,  112.50,11);
INSERT INTO TRANSACTIONS VALUES(15,'BUY', 'Upstox',     TO_DATE('2023-05-01','YYYY-MM-DD'),127,  235.00,12);
INSERT INTO TRANSACTIONS VALUES(16,'SELL','Upstox',     TO_DATE('2023-09-15','YYYY-MM-DD'), 50,  242.00,12);
INSERT INTO TRANSACTIONS VALUES(17,'BUY', 'Zerodha',    TO_DATE('2023-07-01','YYYY-MM-DD'), 30,  440.00,13);
INSERT INTO TRANSACTIONS VALUES(18,'BUY', 'Paytm Money',TO_DATE('2023-08-01','YYYY-MM-DD'),  8, 2840.00,14);
INSERT INTO TRANSACTIONS VALUES(19,'BUY', 'Zerodha',    TO_DATE('2023-10-01','YYYY-MM-DD'), 15, 1650.00,10);

-- ── GOAL ──────────────────────────────────────────────────────────────────────
INSERT INTO GOAL VALUES(10,  500000, 36,'SIP','Europe Trip',      12.0,10);
INSERT INTO GOAL VALUES(11,  200000, 24,'RD', 'New Laptop',        7.5,10);
INSERT INTO GOAL VALUES(12, 1500000, 60,'SIP','Car Purchase',      12.0,11);
INSERT INTO GOAL VALUES(13, 5000000,120,'SIP','Home Down Payment', 13.0,11);
INSERT INTO GOAL VALUES(14,  300000, 18,'FD', 'Emergency Fund',    7.0,12);
INSERT INTO GOAL VALUES(15,  100000, 12,'RD', 'Vacation',          7.5,13);
INSERT INTO GOAL VALUES(16, 2000000, 84,'SIP','Child Education',   14.0,14);
INSERT INTO GOAL VALUES(17,  750000, 48,'MF', 'Wedding Fund',      12.0,15);
INSERT INTO GOAL VALUES(18,10000000,240,'SIP','Retirement',        12.0,16);
INSERT INTO GOAL VALUES(19,  250000, 24,'FD', 'Bike Purchase',      7.2,17);

-- ── CANDLESTICK_PATTERN ───────────────────────────────────────────────────────
INSERT INTO CANDLESTICK_PATTERN VALUES(10,'Doji',            'Neutral', 'Open and close are nearly equal, forming a cross shape.','Indecision in the market. Watch for the next candle to determine breakout direction.','doji.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(11,'Hammer',          'Bullish', 'Small body at the top with a long lower shadow (2x body).','Potential bullish reversal after a downtrend. Buyers are stepping in.','hammer.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(12,'Inverted Hammer', 'Bullish', 'Small body at the bottom with a long upper shadow.','Potential bullish reversal. Confirm with the next candle.','inv_hammer.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(13,'Bullish Engulfing','Bullish','Large green candle fully engulfs the prior smaller red candle.','Strong bullish reversal signal. Buyers have overwhelmed sellers.','bull_engulf.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(14,'Bearish Engulfing','Bearish','Large red candle fully engulfs the prior smaller green candle.','Strong bearish reversal signal. Sellers have overwhelmed buyers.','bear_engulf.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(15,'Morning Star',    'Bullish', 'Three candles: large red, small body (gap down), large green.','Reliable bullish reversal at market bottoms. Confirms trend change.','morning_star.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(16,'Evening Star',    'Bearish', 'Three candles: large green, small body (gap up), large red.','Reliable bearish reversal at market tops. Confirms trend change.','evening_star.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(17,'Shooting Star',   'Bearish', 'Small body near the low, long upper shadow after an uptrend.','Bearish reversal signal. Bulls attempted a rally but failed.','shooting_star.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(18,'Spinning Top',    'Neutral', 'Small body with upper and lower shadows of similar length.','Indecision between buyers and sellers. Trend may continue or reverse.','spinning_top.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(19,'Marubozu',        'Bullish/Bearish','Full body candle with no upper or lower shadows.','Strong momentum in the direction of the candle. No indecision.','marubozu.png');

-- ── CHART_PATTERN ─────────────────────────────────────────────────────────────
INSERT INTO CHART_PATTERN VALUES(10,'Head and Shoulders',         'Reversal',    'Three peaks where the middle peak (head) is the highest, flanked by two lower peaks (shoulders).','Bearish reversal pattern. Sell when price breaks below the neckline connecting the two troughs.','head_shoulders.png');
INSERT INTO CHART_PATTERN VALUES(11,'Inverse Head and Shoulders', 'Reversal',    'Three troughs where the middle trough (head) is the lowest, flanked by two higher troughs.','Bullish reversal pattern. Buy when price breaks above the neckline.','inv_head_shoulders.png');
INSERT INTO CHART_PATTERN VALUES(12,'Double Top',                 'Reversal',    'Two peaks at approximately the same price level with a trough in between.','Bearish reversal. Sell when price breaks below the trough support level.','double_top.png');
INSERT INTO CHART_PATTERN VALUES(13,'Double Bottom',              'Reversal',    'Two troughs at approximately the same price level with a peak in between.','Bullish reversal. Buy when price breaks above the peak resistance level.','double_bottom.png');
INSERT INTO CHART_PATTERN VALUES(14,'Ascending Triangle',         'Continuation','Flat upper resistance line with a rising lower trendline forming higher lows.','Bullish continuation. Buy on breakout above the flat resistance with volume.','asc_triangle.png');
INSERT INTO CHART_PATTERN VALUES(15,'Descending Triangle',        'Continuation','Flat lower support line with a descending upper trendline forming lower highs.','Bearish continuation. Sell on breakdown below the flat support with volume.','desc_triangle.png');
INSERT INTO CHART_PATTERN VALUES(16,'Symmetrical Triangle',       'Continuation','Converging trendlines with lower highs and higher lows forming a wedge.','Breakout expected in the direction of the prior trend. Watch for volume surge.','sym_triangle.png');
INSERT INTO CHART_PATTERN VALUES(17,'Bull Flag',                  'Continuation','A sharp price rise (flagpole) followed by a small downward or sideways channel (flag).','Bullish continuation. Buy on breakout above the flag upper boundary.','bull_flag.png');
INSERT INTO CHART_PATTERN VALUES(18,'Bear Flag',                  'Continuation','A sharp price decline (flagpole) followed by a small upward or sideways channel (flag).','Bearish continuation. Sell on breakdown below the flag lower boundary.','bear_flag.png');
INSERT INTO CHART_PATTERN VALUES(19,'Cup and Handle',             'Continuation','A U-shaped recovery (cup) followed by a small downward drift (handle).','Bullish pattern. Buy on breakout above the handle resistance with high volume.','cup_handle.png');

-- ── FINANCIAL_SCORE (sample computed scores) ─────────────────────────────────
INSERT INTO FINANCIAL_SCORE VALUES(10,10,72.5,22.0,18.5,15.0,17.0,TO_DATE('2024-03-01','YYYY-MM-DD'));
INSERT INTO FINANCIAL_SCORE VALUES(11,11,68.0,20.0,16.0,12.0,20.0,TO_DATE('2024-03-01','YYYY-MM-DD'));
INSERT INTO FINANCIAL_SCORE VALUES(12,12,81.5,25.0,20.0,18.0,18.5,TO_DATE('2024-03-01','YYYY-MM-DD'));
INSERT INTO FINANCIAL_SCORE VALUES(13,13,45.0,12.0,10.0, 8.0,15.0,TO_DATE('2024-03-01','YYYY-MM-DD'));
INSERT INTO FINANCIAL_SCORE VALUES(14,14,63.5,18.0,15.0,12.0,18.5,TO_DATE('2024-03-01','YYYY-MM-DD'));
INSERT INTO FINANCIAL_SCORE VALUES(15,15,55.0,16.0,12.0,10.0,17.0,TO_DATE('2024-03-01','YYYY-MM-DD'));
INSERT INTO FINANCIAL_SCORE VALUES(16,16,49.5,14.0,10.0, 8.0,17.5,TO_DATE('2024-03-01','YYYY-MM-DD'));
INSERT INTO FINANCIAL_SCORE VALUES(17,17,38.0,10.0, 8.0, 5.0,15.0,TO_DATE('2024-03-01','YYYY-MM-DD'));
INSERT INTO FINANCIAL_SCORE VALUES(18,18,77.0,24.0,18.0,16.0,19.0,TO_DATE('2024-03-01','YYYY-MM-DD'));
INSERT INTO FINANCIAL_SCORE VALUES(19,19,61.0,18.0,14.0,12.0,17.0,TO_DATE('2024-03-01','YYYY-MM-DD'));

COMMIT;

-- ============================================================
--  VERIFICATION — check row counts
-- ============================================================
SELECT 'USERS'                AS tbl, COUNT(*) AS rows FROM USERS                UNION ALL
SELECT 'STOCK',                        COUNT(*)         FROM STOCK                UNION ALL
SELECT 'MUTUAL_FUND',                  COUNT(*)         FROM MUTUAL_FUND          UNION ALL
SELECT 'FD',                           COUNT(*)         FROM FD                   UNION ALL
SELECT 'BOND',                         COUNT(*)         FROM BOND                 UNION ALL
SELECT 'COMMODITY',                    COUNT(*)         FROM COMMODITY            UNION ALL
SELECT 'PORTFOLIO',                    COUNT(*)         FROM PORTFOLIO            UNION ALL
SELECT 'PORTFOLIO_ASSET_SPLIT',        COUNT(*)         FROM PORTFOLIO_ASSET_SPLIT UNION ALL
SELECT 'INCOME',                       COUNT(*)         FROM INCOME               UNION ALL
SELECT 'EXPENSES',                     COUNT(*)         FROM EXPENSES             UNION ALL
SELECT 'INVESTMENT',                   COUNT(*)         FROM INVESTMENT           UNION ALL
SELECT 'TRANSACTIONS',                 COUNT(*)         FROM TRANSACTIONS         UNION ALL
SELECT 'GOAL',                         COUNT(*)         FROM GOAL                 UNION ALL
SELECT 'CANDLESTICK_PATTERN',          COUNT(*)         FROM CANDLESTICK_PATTERN  UNION ALL
SELECT 'CHART_PATTERN',                COUNT(*)         FROM CHART_PATTERN        UNION ALL
SELECT 'FINANCIAL_SCORE',              COUNT(*)         FROM FINANCIAL_SCORE;
