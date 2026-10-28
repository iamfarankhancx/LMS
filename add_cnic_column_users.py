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
        cur.execute("ALTER TABLE users ADD COLUMN cnic TEXT")
        print("Added column 'cnic' to 'users' table successfully.")
    except sqlite3.OperationalError as e:
        print(f"Column 'cnic' already exists or error: {e}")
        
    conn.commit()
    conn.close()

if __name__ == '__main__':
    update()
