import sqlite3
from datetime import datetime

conn = sqlite3.connect(
    "attendance.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    date TEXT,
    time TEXT,
    status TEXT
)
""")

conn.commit()

marked_students = set()

def mark_attendance(name):

    global marked_students

    today_date = datetime.now().strftime("%Y-%m-%d")

    unique_key = f"{name}_{today_date}"

    if unique_key in marked_students:
        return

    current_time = datetime.now().strftime("%H:%M:%S")

    local_conn = sqlite3.connect(
        "attendance.db",
        check_same_thread=False
    )

    local_cursor = local_conn.cursor()

    local_cursor.execute("""
    INSERT INTO attendance (name, date, time, status)
    VALUES (?, ?, ?, ?)
    """, (name, today_date, current_time, "Present"))

    local_conn.commit()

    local_conn.close()

    marked_students.add(unique_key)

    print(f"{name} attendance marked")