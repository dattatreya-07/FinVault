
CREATE TABLE expenses (
  expense_id   NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id      NUMBER,
  category     VARCHAR2(50),
  amount       NUMBER,
  expense_date DATE,
  note         VARCHAR2(250),
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE salary_details (
  salary_id       NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id         NUMBER,
  basic_salary    NUMBER,
  hra             NUMBER,
  da              NUMBER,
  other_allowance NUMBER,
  gross_salary    NUMBER,
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE tax_calculation (
  calc_id        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id        NUMBER,
  taxable_income NUMBER,
  income_tax     NUMBER,
  cess           NUMBER,
  total_tax      NUMBER,
  created_at     DATE
);

CREATE TABLE tax_calculation_details (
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
  FOREIGN KEY (calc_id) REFERENCES tax_calculation(calc_id),
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE user_profile (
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
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- OHLC market data (offline simulation)
CREATE TABLE OHLC_DATA (
  ohlc_id      NUMBER PRIMARY KEY,
  stock_id     NUMBER,
  trade_date   DATE NOT NULL,
  open_price   NUMBER,
  high_price   NUMBER,
  low_price    NUMBER,
  close_price  NUMBER,
  volume       NUMBER,
  FOREIGN KEY (stock_id) REFERENCES STOCK(stock_id)
);

-- Candlestick educational patterns
CREATE TABLE CANDLESTICK_PATTERN (
  pattern_id    NUMBER PRIMARY KEY,
  pattern_name  VARCHAR2(100),
  pattern_type  VARCHAR2(20),   -- Bullish / Bearish / Neutral
  description   VARCHAR2(500),
  interpretation VARCHAR2(500),
  image_path    VARCHAR2(200)
);

-- Chart patterns (technical analysis)
CREATE TABLE CHART_PATTERN (
  cp_id         NUMBER PRIMARY KEY,
  pattern_name  VARCHAR2(100),
  pattern_type  VARCHAR2(20),   -- Reversal / Continuation
  description   VARCHAR2(500),
  interpretation VARCHAR2(500),
  image_path    VARCHAR2(200)
);

-- Financial health scores (historical)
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

INSERT INTO USERS VALUES(1,'Arjun Sharma', TO_DATE('1992-05-14','YYYY-MM-DD'),'9876543210','arjun@mail.com',  'Chennai',   '600001','Anna Salai',   '12A','1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(2,'Priya Nair',   TO_DATE('1995-08-22','YYYY-MM-DD'),'9123456789','priya@mail.com',  'Bangalore', '560001','MG Road',      '5B', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(3,'Ravi Kumar',   TO_DATE('1988-11-03','YYYY-MM-DD'),'9988776655','ravi@mail.com',   'Mumbai',    '400001','Marine Drive', '8C', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(4,'Sneha Rao',    TO_DATE('1997-02-17','YYYY-MM-DD'),'9000112233','sneha@mail.com',  'Hyderabad', '500001','Banjara Hills','22', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(5,'Karthik Menon',TO_DATE('1990-07-09','YYYY-MM-DD'),'9112233445','karthik@mail.com','Kochi',     '682001','MG Road',      '3A', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(6,'Divya Iyer',   TO_DATE('1993-12-30','YYYY-MM-DD'),'9445566778','divya@mail.com',  'Chennai',   '600018','T Nagar',      '7',  '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(7,'Arun Patel',   TO_DATE('1985-04-25','YYYY-MM-DD'),'9334455667','arun@mail.com',   'Ahmedabad', '380001','CG Road',      '15', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(8,'Meera Joshi',  TO_DATE('1999-09-11','YYYY-MM-DD'),'9667788990','meera@mail.com',  'Pune',      '411001','FC Road',      '9D', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(9,'Suresh Pillai',TO_DATE('1982-06-06','YYYY-MM-DD'),'9551122334','suresh@mail.com', 'Trivandrum','695001','Statue Road',  '1',  '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');
INSERT INTO USERS VALUES(10,'Lakshmi Devi',TO_DATE('1994-03-19','YYYY-MM-DD'),'9220033445','lakshmi@mail.com','Chennai',   '600010','Mylapore',     '4B', '1d95a4c6d681ede5b18c89b21ceb46bfea7b8e4d8f824107615a2ee297493710');

-- INCOME
INSERT INTO INCOME VALUES(1,'Salary',75000,'Salary',TO_DATE('2024-01-01','YYYY-MM-DD'),1);
INSERT INTO INCOME VALUES(2,'Freelance',20000,'Business',TO_DATE('2024-01-15','YYYY-MM-DD'),1);
INSERT INTO INCOME VALUES(3,'Salary',90000,'Salary',TO_DATE('2024-01-01','YYYY-MM-DD'),2);
INSERT INTO INCOME VALUES(4,'Rental',15000,'Passive',TO_DATE('2024-01-05','YYYY-MM-DD'),2);
INSERT INTO INCOME VALUES(5,'Salary',120000,'Salary',TO_DATE('2024-01-01','YYYY-MM-DD'),3);
INSERT INTO INCOME VALUES(6,'Dividends',5000,'Passive',TO_DATE('2024-01-10','YYYY-MM-DD'),3);
INSERT INTO INCOME VALUES(7,'Salary',60000,'Salary',TO_DATE('2024-02-01','YYYY-MM-DD'),4);
INSERT INTO INCOME VALUES(8,'Salary',85000,'Salary',TO_DATE('2024-02-01','YYYY-MM-DD'),5);
INSERT INTO INCOME VALUES(9,'Consulting',30000,'Business',TO_DATE('2024-02-10','YYYY-MM-DD'),5);
INSERT INTO INCOME VALUES(10,'Salary',70000,'Salary',TO_DATE('2024-02-01','YYYY-MM-DD'),6);

-- SALARY_DETAILS (10 rows)
INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary) VALUES(1,50000,15000,5000,5000,75000);
INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary) VALUES(2,60000,18000,6000,6000,90000);
INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary) VALUES(3,80000,24000,8000,8000,120000);
INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary) VALUES(4,40000,12000,4000,4000,60000);
INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary) VALUES(5,56000,16800,5600,6600,85000);
INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary) VALUES(6,46000,13800,4600,5600,70000);
INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary) VALUES(7,52000,15600,5200,6200,78000);
INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary) VALUES(8,48000,14400,4800,5800,73000);
INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary) VALUES(9,65000,19500,6500,7500,98500);
INSERT INTO SALARY_DETAILS(user_id,basic_salary,hra,da,other_allowance,gross_salary) VALUES(10,54000,16200,5400,6400,82000);

-- USER_PROFILE (10 rows)
INSERT INTO USER_PROFILE(user_id,pan_no,aadhaar_no,employer_name,designation,address_line1,address_line2,city,state,pincode,created_at,updated_at)
VALUES(1,'ABCDE1234F','1234-5678-9001','FinVault Demo Co','Analyst','12A Anna Salai','Near Central','Chennai','TN','600001',SYSDATE,SYSDATE);
INSERT INTO USER_PROFILE VALUES(2,'PQRSX5678L','1234-5678-9002','FinVault Demo Co','Engineer','5B MG Road','Opp Metro','Bangalore','KA','560001',SYSDATE,SYSDATE);
INSERT INTO USER_PROFILE VALUES(3,'LMNOP1122Z','1234-5678-9003','FinVault Demo Co','Manager','8C Marine Drive','Sea View','Mumbai','MH','400001',SYSDATE,SYSDATE);
INSERT INTO USER_PROFILE VALUES(4,'HJKLA7788Q','1234-5678-9004','FinVault Demo Co','Designer','22 Banjara Hills','Road 12','Hyderabad','TS','500001',SYSDATE,SYSDATE);
INSERT INTO USER_PROFILE VALUES(5,'WERTY9988P','1234-5678-9005','FinVault Demo Co','Consultant','3A MG Road','Suite 3','Kochi','KL','682001',SYSDATE,SYSDATE);
INSERT INTO USER_PROFILE VALUES(6,'ZXCVB2233N','1234-5678-9006','FinVault Demo Co','Executive','7 T Nagar','Shop Line','Chennai','TN','600018',SYSDATE,SYSDATE);
INSERT INTO USER_PROFILE VALUES(7,'ASDFG4455M','1234-5678-9007','FinVault Demo Co','Supervisor','15 CG Road','Block A','Ahmedabad','GJ','380001',SYSDATE,SYSDATE);
INSERT INTO USER_PROFILE VALUES(8,'QAZWS6677K','1234-5678-9008','FinVault Demo Co','Intern','9D FC Road','Apt 9','Pune','MH','411001',SYSDATE,SYSDATE);
INSERT INTO USER_PROFILE VALUES(9,'EDCRF8899J','1234-5678-9009','FinVault Demo Co','Director','1 Statue Road','Near Park','Trivandrum','KL','695001',SYSDATE,SYSDATE);
INSERT INTO USER_PROFILE VALUES(10,'TGBNH5566H','1234-5678-9010','FinVault Demo Co','Officer','4B Mylapore','Temple St','Chennai','TN','600010',SYSDATE,SYSDATE);

-- TAX_CALCULATION (10 rows) — override identity for demo data
INSERT INTO TAX_CALCULATION(calc_id,user_id,taxable_income,income_tax,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(1,1,650000,32500,1300,33800,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION(calc_id,user_id,taxable_income,income_tax,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(2,2,780000,48000,1920,49920,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION(calc_id,user_id,taxable_income,income_tax,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(3,3,1050000,112500,4500,117000,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION(calc_id,user_id,taxable_income,income_tax,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(4,4,520000,13500,540,14040,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION(calc_id,user_id,taxable_income,income_tax,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(5,5,700000,0,0,0,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION(calc_id,user_id,taxable_income,income_tax,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(6,6,610000,15500,620,16120,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION(calc_id,user_id,taxable_income,income_tax,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(7,7,690000,19500,780,20280,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION(calc_id,user_id,taxable_income,income_tax,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(8,8,660000,18000,720,18720,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION(calc_id,user_id,taxable_income,income_tax,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(9,9,920000,84000,3360,87360,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION(calc_id,user_id,taxable_income,income_tax,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(10,10,740000,42000,1680,43680,TO_DATE('2024-03-31','YYYY-MM-DD'));

-- TAX_CALCULATION_DETAILS (10 rows) — override identity for demo data
INSERT INTO TAX_CALCULATION_DETAILS(
  detail_id,calc_id,user_id,fy,regime,gross_salary,standard_deduction,basic_plus_da,
  hra_received,rent_paid,is_metro,hra_exempt,deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,
  taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,cess,total_tax,created_at
) OVERRIDING SYSTEM VALUE VALUES(
  1,1,1,'2023-24','New',75000,50000,55000,180000,240000,1,0,150000,12000,50000,0,650000,32500,0,32500,1300,33800,TO_DATE('2024-03-31','YYYY-MM-DD')
);
INSERT INTO TAX_CALCULATION_DETAILS(detail_id,calc_id,user_id,fy,regime,gross_salary,standard_deduction,basic_plus_da,hra_received,rent_paid,is_metro,hra_exempt,deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(2,2,2,'2023-24','New',90000,50000,66000,216000,270000,1,0,150000,18000,50000,0,780000,48000,0,48000,1920,49920,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION_DETAILS(detail_id,calc_id,user_id,fy,regime,gross_salary,standard_deduction,basic_plus_da,hra_received,rent_paid,is_metro,hra_exempt,deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(3,3,3,'2023-24','Old',120000,50000,88000,288000,360000,1,100000,150000,25000,50000,10000,1050000,112500,0,112500,4500,117000,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION_DETAILS(detail_id,calc_id,user_id,fy,regime,gross_salary,standard_deduction,basic_plus_da,hra_received,rent_paid,is_metro,hra_exempt,deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(4,4,4,'2023-24','Old',60000,50000,44000,144000,180000,0,60000,120000,12000,25000,0,520000,13500,0,13500,540,14040,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION_DETAILS(detail_id,calc_id,user_id,fy,regime,gross_salary,standard_deduction,basic_plus_da,hra_received,rent_paid,is_metro,hra_exempt,deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(5,5,5,'2023-24','New',85000,50000,61600,204000,240000,0,0,150000,15000,50000,0,700000,0,0,0,0,0,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION_DETAILS(detail_id,calc_id,user_id,fy,regime,gross_salary,standard_deduction,basic_plus_da,hra_received,rent_paid,is_metro,hra_exempt,deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(6,6,6,'2023-24','New',70000,50000,50600,168000,210000,1,0,150000,10000,50000,0,610000,15500,0,15500,620,16120,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION_DETAILS(detail_id,calc_id,user_id,fy,regime,gross_salary,standard_deduction,basic_plus_da,hra_received,rent_paid,is_metro,hra_exempt,deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(7,7,7,'2023-24','New',78000,50000,57200,187200,228000,0,0,150000,12000,50000,0,690000,19500,0,19500,780,20280,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION_DETAILS(detail_id,calc_id,user_id,fy,regime,gross_salary,standard_deduction,basic_plus_da,hra_received,rent_paid,is_metro,hra_exempt,deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(8,8,8,'2023-24','New',73000,50000,52800,175200,216000,0,0,150000,9000,50000,0,660000,18000,0,18000,720,18720,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION_DETAILS(detail_id,calc_id,user_id,fy,regime,gross_salary,standard_deduction,basic_plus_da,hra_received,rent_paid,is_metro,hra_exempt,deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(9,9,9,'2023-24','Old',98500,50000,71500,236400,300000,1,90000,150000,25000,50000,5000,920000,84000,0,84000,3360,87360,TO_DATE('2024-03-31','YYYY-MM-DD'));
INSERT INTO TAX_CALCULATION_DETAILS(detail_id,calc_id,user_id,fy,regime,gross_salary,standard_deduction,basic_plus_da,hra_received,rent_paid,is_metro,hra_exempt,deduction_80c,deduction_80d,deduction_nps_80ccd1b,other_deductions,taxable_income,tax_before_rebate,rebate_87a,tax_after_rebate,cess,total_tax,created_at)
OVERRIDING SYSTEM VALUE VALUES(10,10,10,'2023-24','New',82000,50000,59400,196800,252000,1,0,150000,14000,50000,0,740000,42000,0,42000,1680,43680,TO_DATE('2024-03-31','YYYY-MM-DD'));

-- EXPENSES (sample dated entries) — ledger schema
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(1,'Utilities',650,TO_DATE('2024-01-03','YYYY-MM-DD'),'Electricity bill');
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(1,'Entertainment',450,TO_DATE('2024-01-06','YYYY-MM-DD'),'Movie');
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(2,'Insurance',1200,TO_DATE('2024-01-08','YYYY-MM-DD'),'Health premium');
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(3,'Rent',18000,TO_DATE('2024-01-01','YYYY-MM-DD'),'House rent');
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(4,'Other',900,TO_DATE('2024-02-10','YYYY-MM-DD'),'Misc');
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(5,'Utilities',520,TO_DATE('2024-02-12','YYYY-MM-DD'),'Internet');
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(6,'Entertainment',300,TO_DATE('2024-02-14','YYYY-MM-DD'),'Dining');
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(7,'Transport',750,TO_DATE('2024-03-02','YYYY-MM-DD'),'Commute');
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(8,'Groceries',250,TO_DATE('2024-03-05','YYYY-MM-DD'),'Snacks');
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(9,'Insurance',2000,TO_DATE('2024-03-09','YYYY-MM-DD'),'Vehicle premium');
INSERT INTO EXPENSES(user_id, category, amount, expense_date, note)
VALUES(10,'EMI',8500,TO_DATE('2024-03-12','YYYY-MM-DD'),'Loan EMI');

-- STOCK
INSERT INTO STOCK VALUES(1,'Reliance Industries','Large Cap','NSE',2850.50,14.2,'Medium',500);
INSERT INTO STOCK VALUES(2,'TCS','Large Cap','NSE',3920.75,12.8,'Low',1000);
INSERT INTO STOCK VALUES(3,'HDFC Bank','Large Cap','NSE',1685.30,11.5,'Low',500);
INSERT INTO STOCK VALUES(4,'Infosys','Large Cap','NSE',1540.60,13.1,'Low',500);
INSERT INTO STOCK VALUES(5,'ICICI Bank','Large Cap','NSE',1120.40,15.3,'Medium',500);
INSERT INTO STOCK VALUES(6,'Kotak Mahindra','Large Cap','NSE',1780.20,10.9,'Low',1000);
INSERT INTO STOCK VALUES(7,'Wipro','Mid Cap','NSE',455.80,9.4,'Medium',500);
INSERT INTO STOCK VALUES(8,'Bajaj Finance','Large Cap','NSE',7250.00,18.6,'Medium',1000);
INSERT INTO STOCK VALUES(9,'Asian Paints','Large Cap','NSE',2890.50,11.2,'Low',500);
INSERT INTO STOCK VALUES(10,'Nifty 50 ETF','ETF','NSE',235.60,12.5,'Low',100);

-- MUTUAL_FUND
INSERT INTO MUTUAL_FUND VALUES(1,'Axis Bluechip Fund',45.23,0,500,13.5,'Low');
INSERT INTO MUTUAL_FUND VALUES(2,'Mirae Asset Large Cap',78.90,0,1000,14.2,'Low');
INSERT INTO MUTUAL_FUND VALUES(3,'Parag Parikh Flexi Cap',55.10,0,1000,16.8,'Medium');
INSERT INTO MUTUAL_FUND VALUES(4,'SBI Small Cap',120.50,3,500,22.3,'High');
INSERT INTO MUTUAL_FUND VALUES(5,'HDFC Mid Cap Opportunities',98.75,0,1000,18.6,'Medium');
INSERT INTO MUTUAL_FUND VALUES(6,'ICICI Pru Technology',95.20,0,100,19.4,'High');
INSERT INTO MUTUAL_FUND VALUES(7,'Kotak Emerging Equity',68.40,0,500,17.9,'Medium');
INSERT INTO MUTUAL_FUND VALUES(8,'Nippon India Liquid',3200.50,0,1000,6.2,'Low');
INSERT INTO MUTUAL_FUND VALUES(9,'UTI Nifty 50 Index',112.30,0,500,12.4,'Low');
INSERT INTO MUTUAL_FUND VALUES(10,'Canara Robeco Equity Tax Saver',89.60,3,500,15.1,'Medium');

-- FD
INSERT INTO FD VALUES(1,'SBI',7.10,12,TO_DATE('2025-01-15','YYYY-MM-DD'),107500,1.00,10000);
INSERT INTO FD VALUES(2,'HDFC Bank',7.25,24,TO_DATE('2026-01-15','YYYY-MM-DD'),115050,1.00,10000);
INSERT INTO FD VALUES(3,'ICICI Bank',7.15,36,TO_DATE('2027-01-15','YYYY-MM-DD'),123456,1.00,10000);
INSERT INTO FD VALUES(4,'Axis Bank',7.50,12,TO_DATE('2025-02-01','YYYY-MM-DD'),107500,1.00,5000);
INSERT INTO FD VALUES(5,'Kotak Bank',7.40,24,TO_DATE('2026-02-01','YYYY-MM-DD'),114800,1.00,5000);
INSERT INTO FD VALUES(6,'Bank of Baroda',6.85,12,TO_DATE('2025-03-01','YYYY-MM-DD'),106850,1.00,10000);
INSERT INTO FD VALUES(7,'Punjab National Bank',6.75,24,TO_DATE('2026-03-01','YYYY-MM-DD'),113500,0.50,10000);
INSERT INTO FD VALUES(8,'Union Bank',6.90,36,TO_DATE('2027-03-01','YYYY-MM-DD'),120000,0.50,10000);
INSERT INTO FD VALUES(9,'Canara Bank',7.00,12,TO_DATE('2025-04-01','YYYY-MM-DD'),107000,1.00,5000);
INSERT INTO FD VALUES(10,'IndusInd Bank',7.75,24,TO_DATE('2026-04-01','YYYY-MM-DD'),115500,1.50,10000);

-- BOND
INSERT INTO BOND VALUES(1,'GOI 2030 Bond',7.26,TO_DATE('2030-01-15','YYYY-MM-DD'),1000,'Low',1000);
INSERT INTO BOND VALUES(2,'GOI 2032 Bond',7.38,TO_DATE('2032-03-20','YYYY-MM-DD'),1000,'Low',1000);
INSERT INTO BOND VALUES(3,'REC Bond',8.05,TO_DATE('2029-06-10','YYYY-MM-DD'),1000,'Low',1000);
INSERT INTO BOND VALUES(4,'NHAI Bond',7.60,TO_DATE('2028-09-15','YYYY-MM-DD'),1000,'Low',5000);
INSERT INTO BOND VALUES(5,'HDFC Bond',8.10,TO_DATE('2027-12-01','YYYY-MM-DD'),1000,'Low',5000);
INSERT INTO BOND VALUES(6,'Tata Capital NCD',9.25,TO_DATE('2026-07-20','YYYY-MM-DD'),1000,'Medium',10000);
INSERT INTO BOND VALUES(7,'Shriram Finance NCD',9.75,TO_DATE('2026-11-30','YYYY-MM-DD'),1000,'Medium',10000);
INSERT INTO BOND VALUES(8,'SBI Perpetual Bond',7.72,TO_DATE('2099-01-01','YYYY-MM-DD'),1000000,'Low',100000);
INSERT INTO BOND VALUES(9,'Bajaj Finance NCD',8.85,TO_DATE('2027-05-15','YYYY-MM-DD'),1000,'Low',10000);
INSERT INTO BOND VALUES(10,'Power Finance Corp',7.95,TO_DATE('2031-02-28','YYYY-MM-DD'),1000,'Low',1000);

-- COMMODITY
INSERT INTO COMMODITY VALUES(1,'Gold','Precious Metal','Low',72500,9.5,1000,'MCX');
INSERT INTO COMMODITY VALUES(2,'Silver','Precious Metal','Medium',85500,8.2,1000,'MCX');
INSERT INTO COMMODITY VALUES(3,'Crude Oil','Energy','High',6800,12.1,5000,'MCX');
INSERT INTO COMMODITY VALUES(4,'Natural Gas','Energy','High',250,15.3,5000,'MCX');
INSERT INTO COMMODITY VALUES(5,'Copper','Base Metal','Medium',820,7.8,5000,'MCX');
INSERT INTO COMMODITY VALUES(6,'Digital Gold','Digital Asset','Low',72500,9.5,100,'Zerodha Gold');
INSERT INTO COMMODITY VALUES(7,'Digital Silver','Digital Asset','Medium',85500,8.2,100,'Zerodha Gold');
INSERT INTO COMMODITY VALUES(8,'Aluminium','Base Metal','Medium',210,5.4,5000,'MCX');
INSERT INTO COMMODITY VALUES(9,'Zinc','Base Metal','Medium',270,6.1,5000,'MCX');
INSERT INTO COMMODITY VALUES(10,'Lead','Base Metal','Medium',185,4.9,5000,'MCX');

-- INVESTMENT
INSERT INTO INVESTMENT VALUES(1,1,'STOCK',1,50000,TO_DATE('2023-01-10','YYYY-MM-DD'),58000,'Active');
INSERT INTO INVESTMENT VALUES(2,1,'MF',3,25000,TO_DATE('2023-03-01','YYYY-MM-DD'),29500,'Active');
INSERT INTO INVESTMENT VALUES(3,1,'FD',1,100000,TO_DATE('2023-06-01','YYYY-MM-DD'),107500,'Active');
INSERT INTO INVESTMENT VALUES(4,2,'STOCK',2,80000,TO_DATE('2023-02-15','YYYY-MM-DD'),92000,'Active');
INSERT INTO INVESTMENT VALUES(5,2,'MF',9,40000,TO_DATE('2023-04-01','YYYY-MM-DD'),44960,'Active');
INSERT INTO INVESTMENT VALUES(6,3,'BOND',1,50000,TO_DATE('2022-12-01','YYYY-MM-DD'),53630,'Active');
INSERT INTO INVESTMENT VALUES(7,3,'STOCK',10,30000,TO_DATE('2023-05-01','YYYY-MM-DD'),33750,'Active');
INSERT INTO INVESTMENT VALUES(8,4,'MF',1,15000,TO_DATE('2023-07-01','YYYY-MM-DD'),17025,'Active');
INSERT INTO INVESTMENT VALUES(9,5,'COMMODITY',1,20000,TO_DATE('2023-08-01','YYYY-MM-DD'),21900,'Active');
INSERT INTO INVESTMENT VALUES(10,5,'FD',4,50000,TO_DATE('2023-09-01','YYYY-MM-DD'),53750,'Active');

-- TRANSACTIONS
INSERT INTO TRANSACTIONS VALUES(1,'BUY','Zerodha',TO_DATE('2023-01-10','YYYY-MM-DD'),17,2800,1);
INSERT INTO TRANSACTIONS VALUES(2,'BUY','Zerodha',TO_DATE('2023-02-15','YYYY-MM-DD'),20,3850,2);
INSERT INTO TRANSACTIONS VALUES(3,'SELL','Zerodha',TO_DATE('2023-06-20','YYYY-MM-DD'),5,2950,1);
INSERT INTO TRANSACTIONS VALUES(4,'BUY','Groww',TO_DATE('2023-03-01','YYYY-MM-DD'),100,250,1);
INSERT INTO TRANSACTIONS VALUES(5,'BUY','Groww',TO_DATE('2023-04-01','YYYY-MM-DD'),355,112.5,2);
INSERT INTO TRANSACTIONS VALUES(6,'BUY','Upstox',TO_DATE('2023-05-01','YYYY-MM-DD'),127,235,3);
INSERT INTO TRANSACTIONS VALUES(7,'SELL','Upstox',TO_DATE('2023-09-15','YYYY-MM-DD'),50,242,3);
INSERT INTO TRANSACTIONS VALUES(8,'BUY','Zerodha',TO_DATE('2023-07-01','YYYY-MM-DD'),30,440,4);
INSERT INTO TRANSACTIONS VALUES(9,'BUY','Paytm Money',TO_DATE('2023-08-01','YYYY-MM-DD'),8,2840,5);
INSERT INTO TRANSACTIONS VALUES(10,'BUY','Zerodha',TO_DATE('2023-10-01','YYYY-MM-DD'),15,1650,1);

-- GOAL
INSERT INTO GOAL VALUES(1,500000,36,'SIP','Europe Trip',12.0,1);
INSERT INTO GOAL VALUES(2,200000,24,'RD','New Laptop',7.5,1);
INSERT INTO GOAL VALUES(3,1500000,60,'SIP','Car Purchase',12.0,2);
INSERT INTO GOAL VALUES(4,5000000,120,'SIP','Home Down Payment',13.0,2);
INSERT INTO GOAL VALUES(5,300000,18,'FD','Emergency Fund',7.0,3);
INSERT INTO GOAL VALUES(6,100000,12,'RD','Vacation',7.5,4);
INSERT INTO GOAL VALUES(7,2000000,84,'SIP','Child Education',14.0,5);
INSERT INTO GOAL VALUES(8,750000,48,'MF','Wedding Fund',12.0,6);
INSERT INTO GOAL VALUES(9,10000000,240,'SIP','Retirement',12.0,7);
INSERT INTO GOAL VALUES(10,250000,24,'FD','Bike Purchase',7.2,8);

-- PORTFOLIO
INSERT INTO PORTFOLIO VALUES(1,'Growth Portfolio',233000,1);
INSERT INTO PORTFOLIO VALUES(2,'Balanced Portfolio',136960,2);
INSERT INTO PORTFOLIO VALUES(3,'Conservative Portfolio',87380,3);
INSERT INTO PORTFOLIO VALUES(4,'Starter Portfolio',17025,4);
INSERT INTO PORTFOLIO VALUES(5,'Diversified Portfolio',75650,5);
INSERT INTO PORTFOLIO VALUES(6,'Income Portfolio',50000,6);
INSERT INTO PORTFOLIO VALUES(7,'Index Portfolio',30000,7);
INSERT INTO PORTFOLIO VALUES(8,'Equity Heavy',120000,8);
INSERT INTO PORTFOLIO VALUES(9,'Debt Heavy',80000,9);
INSERT INTO PORTFOLIO VALUES(10,'Gold Portfolio',40000,10);

-- PORTFOLIO_ASSET_SPLIT
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(1,1,'STOCK',40);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(2,1,'MF',35);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(3,1,'FD',25);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(4,2,'STOCK',50);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(5,2,'MF',30);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(6,2,'BOND',20);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(7,3,'BOND',50);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(8,3,'FD',30);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(9,3,'MF',20);
INSERT INTO PORTFOLIO_ASSET_SPLIT VALUES(10,5,'COMMODITY',25);

-- CANDLESTICK_PATTERN
INSERT INTO CANDLESTICK_PATTERN VALUES(1,'Doji','Neutral','Open and close are nearly equal, forming a cross.','Indecision in the market; watch for breakout direction.','doji.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(2,'Hammer','Bullish','Small body at top, long lower shadow.','Potential bullish reversal after downtrend.','hammer.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(3,'Inverted Hammer','Bullish','Small body at bottom, long upper shadow.','Potential bullish reversal; confirm with next candle.','inv_hammer.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(4,'Bullish Engulfing','Bullish','Large green candle engulfs prior red candle.','Strong bullish reversal signal.','bull_engulf.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(5,'Bearish Engulfing','Bearish','Large red candle engulfs prior green candle.','Strong bearish reversal signal.','bear_engulf.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(6,'Morning Star','Bullish','3-candle pattern: down, small, up.','Reliable bullish reversal at market bottoms.','morning_star.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(7,'Evening Star','Bearish','3-candle pattern: up, small, down.','Reliable bearish reversal at market tops.','evening_star.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(8,'Shooting Star','Bearish','Small body at bottom, long upper shadow after uptrend.','Bearish reversal signal.','shooting_star.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(9,'Spinning Top','Neutral','Small body with upper and lower shadows.','Indecision; trend may continue or reverse.','spinning_top.png');
INSERT INTO CANDLESTICK_PATTERN VALUES(10,'Marubozu','Bullish/Bearish','Full body candle with no shadows.','Strong momentum in the candle direction.','marubozu.png');

-- CHART_PATTERN
INSERT INTO CHART_PATTERN VALUES(1,'Head and Shoulders','Reversal','Three peaks; middle is highest.','Bearish reversal; sell on neckline break.','head_shoulders.png');
INSERT INTO CHART_PATTERN VALUES(2,'Inverse Head and Shoulders','Reversal','Three troughs; middle is lowest.','Bullish reversal; buy on neckline break.','inv_head_shoulders.png');
INSERT INTO CHART_PATTERN VALUES(3,'Double Top','Reversal','Two peaks at same level.','Bearish reversal; sell on support break.','double_top.png');
INSERT INTO CHART_PATTERN VALUES(4,'Double Bottom','Reversal','Two troughs at same level.','Bullish reversal; buy on resistance break.','double_bottom.png');
INSERT INTO CHART_PATTERN VALUES(5,'Ascending Triangle','Continuation','Flat top, rising bottom.','Bullish continuation; buy on breakout.','asc_triangle.png');
INSERT INTO CHART_PATTERN VALUES(6,'Descending Triangle','Continuation','Flat bottom, falling top.','Bearish continuation; sell on breakdown.','desc_triangle.png');
INSERT INTO CHART_PATTERN VALUES(7,'Symmetrical Triangle','Continuation','Converging highs and lows.','Breakout in prior trend direction.','sym_triangle.png');
INSERT INTO CHART_PATTERN VALUES(8,'Bull Flag','Continuation','Sharp rise followed by small consolidation.','Bullish continuation; buy on flag breakout.','bull_flag.png');
INSERT INTO CHART_PATTERN VALUES(9,'Bear Flag','Continuation','Sharp decline followed by small consolidation.','Bearish continuation; sell on flag breakdown.','bear_flag.png');
INSERT INTO CHART_PATTERN VALUES(10,'Cup and Handle','Continuation','U-shape followed by small dip.','Bullish; buy on handle breakout.','cup_handle.png');

COMMIT;
