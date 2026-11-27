import sqlite3

conn = sqlite3.connect("exercise2_attendance.db")
conn.execute("PRAGMA foreign_keys = ON;")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL UNIQUE,
    course TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    attendance_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
)
""")
conn.commit()

cursor.executemany(
    "INSERT OR IGNORE INTO students (full_name, course) VALUES (?, ?)",
    [
        ("Anna Reyes", "BS ECE"),
        ("Carlos Dela Cruz", "BS EE"),
        ("Mika Santos", "BS CE"),
    ],
)
conn.commit()


def resolve_student_id(identifier):
    identifier = identifier.strip()
    if identifier.isdigit():
        cursor.execute(
            "SELECT student_id, full_name FROM students WHERE student_id = ?",
            (int(identifier),),
        )
    else:
        cursor.execute(
            "SELECT student_id, full_name FROM students WHERE LOWER(full_name) = LOWER(?)",
            (identifier,),
        )
    return cursor.fetchone()


def mark_attendance():
    cursor.execute("SELECT student_id, full_name, course FROM students")
    for sid, name, crs in cursor.fetchall():
        print(f"{sid}: {name} ({crs})")

    ident = input("Enter Student ID or Full Name: ")
    student = resolve_student_id(ident)
    if not student:
        print("Student not found.")
        return

    att_date = input("Enter date (YYYY-MM-DD): ").strip()
    status = input("Status (Present/Absent): ").strip().capitalize()
    if status not in ("Present", "Absent"):
        print("Invalid status. Use Present or Absent.")
        return

    cursor.execute("""
        INSERT INTO attendance (student_id, attendance_date, status)
        VALUES (?, DATE(?), ?)
    """, (student[0], att_date, status))
    conn.commit()
    print(f"Recorded {status} for {student[1]} on {att_date}.")


def filter_by_student():
    ident = input("Enter Student ID or Full Name: ")
    student = resolve_student_id(ident)
    if not student:
        print("Student not found.")
        return

    cursor.execute("""
        SELECT s.full_name, DATE(a.attendance_date), a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE a.student_id = ?
        ORDER BY DATE(a.attendance_date) DESC
    """, (student[0],))
    for row in cursor.fetchall():
        print(row)


def filter_by_date():
    att_date = input("Enter date to filter (YYYY-MM-DD): ").strip()
    cursor.execute("""
        SELECT s.full_name, DATE(a.attendance_date), a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE DATE(a.attendance_date) = DATE(?)
        ORDER BY s.full_name ASC
    """, (att_date,))
    for row in cursor.fetchall():
        print(row)


def exercise2_cli():
    while True:
        print("\n[1] Mark Attendance  [2] Filter by Student  [3] Filter by Date  [4] Exit")
        ch = input("Choice: ").strip()
        if ch == "1":
            mark_attendance()
        elif ch == "2":
            filter_by_student()
        elif ch == "3":
            filter_by_date()
        elif ch == "4":
            break
        else:
            print("Invalid choice.")


exercise2_cli()