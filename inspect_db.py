import sqlite3
import os

def print_table(headers, rows, widths):
    # Print border line
    border = "+" + "+".join(["-" * (w + 2) for w in widths]) + "+"
    print(border)
    
    # Print header line
    header_line = "|" + "|".join([f" {h:<{w}} " for h, w in zip(headers, widths)]) + "|"
    print(header_line)
    print(border)
    
    # Print data rows
    for row in rows:
        row_str = "|" + "|".join([f" {str(val):<{w}} " for val, w in zip(row, widths)]) + "|"
        print(row_str)
        
    print(border)

def inspect():
    db_path = os.path.join(os.path.dirname(__file__), 'institute_lms.db')
    if not os.path.exists(db_path):
        print(f"Error: Database file not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    print("\n" + "=" * 115)
    print("                                   IVT INSTITUTE LMS DATABASE USERS REPORT")
    print("=" * 115)

    try:
        cur.execute("SELECT id, username, email, full_name, role, department_id FROM users ORDER BY role, id")
        users = cur.fetchall()
        
        superadmins = [u for u in users if u[4] == 'superadmin']
        admins = [u for u in users if u[4] == 'admin']
        students = [u for u in users if u[4] == 'student']
        
        # 1. Super Admin accounts
        print(f"\n[1] SUPER ADMINISTRATORS ({len(superadmins)} Total):")
        superadmin_rows = [(s[0], s[3], s[1], s[2]) for s in superadmins]
        print_table(["ID", "Full Name", "Username", "Email Address"], superadmin_rows, [4, 30, 15, 35])
            
        # 2. Department Admin accounts
        print(f"\n[2] DEPARTMENT ADMINISTRATORS ({len(admins)} Total):")
        admin_rows = []
        for a in admins:
            dept_name = "Unassigned"
            if a[5]:
                cur.execute("SELECT name FROM departments WHERE id = ?", (a[5],))
                dept = cur.fetchone()
                if dept:
                    dept_name = dept[0]
            # Truncate department name if too long to fit nicely
            if len(dept_name) > 28:
                dept_name = dept_name[:25] + "..."
            admin_rows.append((a[0], a[3], a[1], a[2], dept_name))
        print_table(["ID", "Full Name", "Username", "Email Address", "Department"], admin_rows, [4, 25, 14, 28, 28])
            
        # 3. Student accounts
        print(f"\n[3] REGISTERED & ENROLLED STUDENTS ({len(students)} Total):")
        student_rows = []
        if students:
            for st in students:
                dept_name = "Unassigned"
                if st[5]:
                    cur.execute("SELECT name FROM departments WHERE id = ?", (st[5],))
                    dept = cur.fetchone()
                    if dept:
                        dept_name = dept[0]
                if len(dept_name) > 28:
                    dept_name = dept_name[:25] + "..."
                student_rows.append((st[0], st[3], st[1], st[2], dept_name))
            print_table(["ID", "Full Name", "Username", "Email Address", "Enrolled Department"], student_rows, [4, 18, 14, 28, 28])
        else:
            print("No students registered yet.")
            
    except sqlite3.OperationalError as e:
        print(f"Error reading users table: {e}")

    print("\n" + "=" * 115)
    conn.close()

if __name__ == '__main__':
    inspect()
