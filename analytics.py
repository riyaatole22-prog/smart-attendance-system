import sqlite3

conn = sqlite3.connect("attendance.db", check_same_thread=False)

cursor = conn.cursor()

def get_all_students():

    cursor.execute("""
    SELECT DISTINCT name FROM attendance
    """)

    return [row[0] for row in cursor.fetchall()]

def calculate_attendance(name):

    cursor.execute("""
    SELECT COUNT(*)
    FROM attendance
    WHERE name=?
    """, (name,))

    present_days = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(DISTINCT date)
    FROM attendance
    """)

    total_classes = cursor.fetchone()[0]

    if total_classes == 0:
        return 0

    percentage = min(
    (present_days / total_classes) * 100,
    100
)
    return round(percentage, 2)
def get_defaulters():

    students = get_all_students()

    defaulters = []

    for student in students:

        percentage = calculate_attendance(student)

        if percentage < 75:

            defaulters.append({
                "name": student,
                "percentage": percentage
            })

    return defaulters