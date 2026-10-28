import sqlite3
import os

def update():
    db_path = os.path.join(os.path.dirname(__file__), 'institute_lms.db')
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    columns_to_add = [
        ("registration_fee", "INTEGER DEFAULT 2000"),
        ("duration", "TEXT DEFAULT '3 Months'"),
        ("outline", "TEXT")
    ]
    
    print("Starting course table schema migration...")
    for col_name, col_type in columns_to_add:
        try:
            cur.execute(f"ALTER TABLE courses ADD COLUMN {col_name} {col_type}")
            print(f"  Added column '{col_name}' successfully.")
        except sqlite3.OperationalError as e:
            # Column might already exist
            print(f"  Column '{col_name}' check: {e}")
            
    conn.commit()
    conn.close()
    print("Course table schema migration complete!")

if __name__ == '__main__':
    update()
