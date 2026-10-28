import sqlite3
import os

def run_migration():
    db_path = os.path.join(os.path.dirname(__file__), 'institute_lms.db')
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        try:
            cur.execute("DROP TABLE IF EXISTS registration_applications")
            print("Dropped old table 'registration_applications' successfully.")
            cur.execute("DROP TABLE IF EXISTS courses")
            print("Dropped old table 'courses' successfully.")
            conn.commit()
        except Exception as e:
            print(f"Error dropping tables: {e}")
        conn.close()
    else:
        print("Database file does not exist yet.")

if __name__ == '__main__':
    run_migration()
