import sqlite3
import os

def update():
    db_path = os.path.join(os.path.dirname(__file__), 'institute_lms.db')
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    try:
        cur.execute("ALTER TABLE users ADD COLUMN plain_password TEXT")
        print("Added column 'plain_password' to 'users' table successfully.")
    except sqlite3.OperationalError as e:
        print(f"Column 'plain_password' check/exists: {e}")
    
    # Update default/existing users with 'admin123' as plain_password if not set
    cur.execute("UPDATE users SET plain_password = 'admin123' WHERE plain_password IS NULL OR plain_password = ''")
    print("Populated empty plain passwords for existing accounts with 'admin123'.")
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    update()
