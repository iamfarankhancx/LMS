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
        ("sdw_name", "TEXT"),
        ("cnic_no", "TEXT"),
        ("whatsapp_no", "TEXT"),
        ("percentage", "TEXT"),
        ("obtain_marks", "TEXT"),
        ("fees_ready", "TEXT"),
        ("fees_received", "TEXT")
    ]
    
    print("Starting database schema migration...")
    for col_name, col_type in columns_to_add:
        try:
            cur.execute(f"ALTER TABLE certificates ADD COLUMN {col_name} {col_type}")
            print(f"  Added column '{col_name}' successfully.")
        except sqlite3.OperationalError as e:
            # Column might already exist
            print(f"  Column '{col_name}' check: {e}")
            
    conn.commit()
    conn.close()
    print("Database schema migration complete!")

if __name__ == '__main__':
    update()
