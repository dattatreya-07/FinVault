"""
fix_users.py — Run this ONCE to insert all 10 sample users with correct
               SHA-256 hashed passwords into Oracle.

Usage:
    python fix_users.py

All 10 users will have password:  Pass@1234
"""
import hashlib
import oracledb

# ── Edit these to match your Oracle setup ────────────────────────────────────
DB_USER     = "your_username"
DB_PASSWORD = "your_password"
DB_DSN      = "localhost:1521/XEPDB1"
# ─────────────────────────────────────────────────────────────────────────────

def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()

USERS = [
    (1,  'Arjun Sharma',  '1992-05-14', '9876543210', 'arjun@mail.com',   'Chennai',    '600001', 'Anna Salai',    '12A', 'Pass@1234'),
    (2,  'Priya Nair',    '1995-08-22', '9123456789', 'priya@mail.com',   'Bangalore',  '560001', 'MG Road',       '5B',  'Pass@1234'),
    (3,  'Ravi Kumar',    '1988-11-03', '9988776655', 'ravi@mail.com',    'Mumbai',     '400001', 'Marine Drive',  '8C',  'Pass@1234'),
    (4,  'Sneha Rao',     '1997-02-17', '9000112233', 'sneha@mail.com',   'Hyderabad',  '500001', 'Banjara Hills', '22',  'Pass@1234'),
    (5,  'Karthik Menon', '1990-07-09', '9112233445', 'karthik@mail.com', 'Kochi',      '682001', 'MG Road',       '3A',  'Pass@1234'),
    (6,  'Divya Iyer',    '1993-12-30', '9445566778', 'divya@mail.com',   'Chennai',    '600018', 'T Nagar',       '7',   'Pass@1234'),
    (7,  'Arun Patel',    '1985-04-25', '9334455667', 'arun@mail.com',    'Ahmedabad',  '380001', 'CG Road',       '15',  'Pass@1234'),
    (8,  'Meera Joshi',   '1999-09-11', '9667788990', 'meera@mail.com',   'Pune',       '411001', 'FC Road',       '9D',  'Pass@1234'),
    (9,  'Suresh Pillai', '1982-06-06', '9551122334', 'suresh@mail.com',  'Trivandrum', '695001', 'Statue Road',   '1',   'Pass@1234'),
    (10, 'Lakshmi Devi',  '1994-03-19', '9220033445', 'lakshmi@mail.com', 'Chennai',    '600010', 'Mylapore',      '4B',  'Pass@1234'),
]

def main():
    conn = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
    cur  = conn.cursor()

    # Remove any existing rows with IDs 1–10 that may have broken hashes
    cur.execute("DELETE FROM USERS WHERE user_id BETWEEN 1 AND 10")
    deleted = cur.rowcount
    if deleted:
        print(f"Removed {deleted} old user row(s).")

    inserted = 0
    for u in USERS:
        uid, name, dob, phone, email, city, pin, street, door, pw = u
        try:
            cur.execute(
                """INSERT INTO USERS(user_id, user_name, dob, phone_num, email,
                                     city, pincode, street, door_no, password)
                   VALUES(:1,:2,TO_DATE(:3,'YYYY-MM-DD'),:4,:5,:6,:7,:8,:9,:10)""",
                (uid, name, dob, phone, email, city, pin, street, door, sha256(pw))
            )
            inserted += 1
            print(f"  ✓ Inserted user {uid}: {name}  ({email})")
        except Exception as e:
            print(f"  ✗ Skipped user {uid} ({email}): {e}")

    conn.commit()
    cur.close()
    conn.close()

    print(f"\nDone — {inserted}/10 users inserted.")
    print("Login with any email above and password:  Pass@1234")
    print(f"\nSHA-256 hash used: {sha256('Pass@1234')}")

if __name__ == "__main__":
    main()
