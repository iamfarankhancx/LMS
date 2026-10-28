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
        cur.execute("ALTER TABLE certificates ADD COLUMN certificate_type TEXT")
        print("Successfully added column 'certificate_type' to 'certificates' table.")
    except sqlite3.OperationalError as e:
        print(f"Column 'certificate_type' check: {e}")
        
    conn.commit()
    conn.close()
    print("Database schema migration complete!")

if __name__ == '__main__':
    update()
