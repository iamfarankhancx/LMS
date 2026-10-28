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
        cur.execute("ALTER TABLE certificates ADD COLUMN photo_filename TEXT")
        print("Successfully added column 'photo_filename' to 'certificates' table.")
    except sqlite3.OperationalError as e:
        print(f"Column 'photo_filename' check: {e}")
        
    conn.commit()
    conn.close()
    print("Database schema migration complete!")

if __name__ == '__main__':
    update()
