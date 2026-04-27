import oracledb

DB_USER = "C##project_user"
DB_PASSWORD = "1234"
DB_DSN = "localhost:1521/XE"

try:
    conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
    print("Connection successful!")
    conn.close()
except Exception as e:
    print(f"Connection failed: {e}")