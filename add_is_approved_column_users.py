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
        cur.execute("ALTER TABLE users ADD COLUMN is_approved BOOLEAN DEFAULT 0")
        print("Added column 'is_approved' to 'users' table successfully.")
    except sqlite3.OperationalError as e:
        print(f"Column 'is_approved' already exists or error: {e}")
        
    # Also update existing users to be approved so we don't break existing accounts
    cur.execute("UPDATE users SET is_approved = 1")
    conn.commit()
    conn.close()

if __name__ == '__main__':
    update()
