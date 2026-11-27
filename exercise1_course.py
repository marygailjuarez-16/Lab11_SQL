import sqlite3

conn = sqlite3.connect("exercise1_enrollment.db")
conn.execute("PRAGMA foreign_keys = ON;")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL UNIQUE,
    course TEXT NOT NULL,
    year_level INTEGER NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS courses (
    course_id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_code TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    enrolled_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
)
""")
conn.commit()

students_data = [
    ("Anna Reyes", "BS ECE", 3),
    ("Carlos Dela Cruz", "BS EE", 2),
    ("Mika Santos", "BS CE", 1),
    ("Liam Mendoza", "BS COE", 4),
    ("Sofia Ramos", "BS ECE", 2),
    ("Noah Bautista", "BS ME", 3),
    ("Chloe Villanueva", "BS IE", 1),
    ("Ethan Flores", "BS COE", 2),
    ("Maya Aquino", "BS EE", 4),
    ("Lucas Navarro", "BS CE", 3),
]
cursor.executemany(
    "INSERT OR IGNORE INTO students (full_name, course, year_level) VALUES (?, ?, ?)",
    students_data,
)

courses_data = [
    ("ECE301", "Signals and Systems"),
    ("EE202", "Electromagnetics"),
    ("CE101", "Statics of Rigid Bodies"),
    ("COE401", "Embedded Systems"),
    ("MATH210", "Differential Equations"),
    ("ME305", "Thermodynamics"),
]
cursor.executemany(
    "INSERT OR IGNORE INTO courses (course_code, title) VALUES (?, ?)",
    courses_data,
)

enrollments_data = [
    (1, 1), (1, 5), (2, 2), (2, 5), (3, 3),
    (4, 4), (4, 5), (5, 1), (5, 4), (6, 6),
    (7, 5), (8, 4), (9, 2), (10, 3), (10, 5),
]
cursor.executemany(
    "INSERT OR IGNORE INTO enrollments (student_id, course_id) VALUES (?, ?)",
    enrollments_data,
)
conn.commit()


def enroll_student():
    cursor.execute("SELECT student_id, full_name FROM students ORDER BY student_id")
    for sid, name in cursor.fetchall():
        print(f"Student {sid}: {name}")

    cursor.execute("SELECT course_id, course_code, title FROM courses ORDER BY course_id")
    for cid, code, title in cursor.fetchall():
        print(f"Course {cid}: {code} - {title}")

    try:
        sid = int(input("Enter Student ID: "))
        cid = int(input("Enter Course ID: "))
    except ValueError:
        print("Invalid ID input.")
        return

    cursor.execute("SELECT full_name FROM students WHERE student_id = ?", (sid,))
    s_row = cursor.fetchone()
    cursor.execute("SELECT course_code FROM courses WHERE course_id = ?", (cid,))
    c_row = cursor.fetchone()

    if not s_row or not c_row:
        print("Warning: Student or Course not found.")
        return

    cursor.execute(
        "SELECT 1 FROM enrollments WHERE student_id = ? AND course_id = ?",
        (sid, cid),
    )
    if cursor.fetchone():
        print(f"Warning: {s_row[0]} is already enrolled in {c_row[0]}!")
        return

    cursor.execute(
        "INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)",
        (sid, cid),
    )
    conn.commit()
    print(f"Enrolled {s_row[0]} in {c_row[0]}.")


def list_courses_by_student():
    try:
        sid = int(input("Enter Student ID: "))
    except ValueError:
        print("Invalid Student ID.")
        return

    cursor.execute("""
        SELECT c.course_code, c.title
        FROM enrollments e
        JOIN courses c ON e.course_id = c.course_id
        WHERE e.student_id = ?
    """, (sid,))
    rows = cursor.fetchall()
    print("Enrolled Courses:", rows if rows else "None")


def list_students_by_course():
    try:
        cid = int(input("Enter Course ID: "))
    except ValueError:
        print("Invalid Course ID.")
        return

    cursor.execute("""
        SELECT s.student_id, s.full_name, s.course
        FROM enrollments e
        JOIN students s ON e.student_id = s.student_id
        WHERE e.course_id = ?
    """, (cid,))
    rows = cursor.fetchall()
    print("Enrolled Students:", rows if rows else "None")


def exercise1_cli():
    while True:
        print("\n[1] Enroll Student  [2] Courses of Student  [3] Students in Course  [4] Exit")
        ch = input("Choice: ").strip()
        if ch == "1":
            enroll_student()
        elif ch == "2":
            list_courses_by_student()
        elif ch == "3":
            list_students_by_course()
        elif ch == "4":
            break
        else:
            print("Invalid choice.")


exercise1_cli()