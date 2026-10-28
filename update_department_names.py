import sqlite3
import os

def update():
    db_path = os.path.join(os.path.dirname(__file__), 'institute_lms.db')
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    updates = [
        ('COMP', 'Computer Course'),
        ('ECOM', 'E-Commerce'),
        ('GRAPHIC', 'Graphic Designing'),
        ('BEAUTY', 'Beautician & Cosmetology'),
        ('FASHION', 'Fashion Designing'),
        ('BARBER', 'Barbering & Male Grooming')
    ]
    
    print("Updating existing database department names...")
    for code, new_name in updates:
        cur.execute("UPDATE departments SET name = ? WHERE code = ?", (new_name, code))
        print(f"  Updated code '{code}' to name '{new_name}'")
        
    conn.commit()
    conn.close()
    print("Department names updated successfully!")

if __name__ == '__main__':
    update()
