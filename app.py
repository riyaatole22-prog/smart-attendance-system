import pandas as pd
import sqlite3
from database import mark_attendance
from flask import Flask, render_template, Response, send_file
import cv2
from prediction import predict_risk
import face_recognition
from analytics import calculate_attendance, get_defaulters
import os
import numpy as np

app = Flask(__name__)

camera = cv2.VideoCapture(0)

known_encodings = []
known_names = []

dataset_path = "dataset"

# Load known faces
for person_name in os.listdir(dataset_path):

    person_folder = os.path.join(dataset_path, person_name)

    for image_name in os.listdir(person_folder):

        image_path = os.path.join(person_folder, image_name)

        image = face_recognition.load_image_file(image_path)

        face_encodings = face_recognition.face_encodings(image)

        if len(face_encodings) > 0:
            encoding = face_encodings[0]

            known_encodings.append(encoding)
            known_names.append(person_name)
            print(f"{person_name} loaded")

print("Faces Loaded Successfully")

def generate_frames():

    while True:

        success, frame = camera.read()

        if not success:
            break

        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)

        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small_frame)

        face_encodings = face_recognition.face_encodings(
            rgb_small_frame,
            face_locations
        )

        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):

            matches = face_recognition.compare_faces(
                known_encodings,
                face_encoding
            )

            name = "Unknown"

            face_distances = face_recognition.face_distance(
                known_encodings,
                face_encoding
            )

            if len(face_distances) > 0:

                best_match_index = np.argmin(face_distances)

                if matches[best_match_index]:
                     name = known_names[best_match_index]
                     if name != "Unknown":
                         mark_attendance(name)

       
                    
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4

            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

            cv2.putText(
                frame,
                name,
                (left, top - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (255, 255, 255),
                2
            )

        ret, buffer = cv2.imencode('.jpg', frame)

        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():

    total_students = len(set(known_names))

    defaulters_data = get_defaulters()

    total_defaulters = len(defaulters_data)

    percentages = []

    for student in set(known_names):

        percentages.append(
            calculate_attendance(student)
        )

    if len(percentages) > 0:
        overall_attendance = round(
            sum(percentages) / len(percentages),
            2
        )
    else:
        overall_attendance = 0

    return render_template(
        'index.html',
        total_students=total_students,
        overall_attendance=overall_attendance,
        total_defaulters=total_defaulters
    )

@app.route('/video')
def video():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'

    )
@app.route('/analytics')
def analytics():

    students = []

    labels = []
    percentages = []

    for name in set(known_names):

        percentage = calculate_attendance(name)

    students.append({
    "name": name,
    "percentage": percentage,
    "risk": predict_risk(name)
})
    labels.append(name)
    percentages.append(percentage)

    return render_template(
        "analytics.html",
        students=students,
        labels=labels,
        percentages=percentages
    )

   
@app.route('/defaulters')
def defaulters():

    data = get_defaulters()

    return render_template(
        "defaulters.html",
        defaulters=data
    )
@app.route('/export')

def export_data():

    conn = sqlite3.connect("attendance.db")

    query = "SELECT * FROM attendance"

    df = pd.read_sql_query(query, conn)

    df.to_csv("attendance_report.csv", index=False)

    conn.close()

    return send_file(
        "attendance_report.csv",
        as_attachment=True
    )
@app.route('/history')

def history():

    conn = sqlite3.connect("attendance.db")

    cursor = conn.cursor()

    cursor.execute("""
    SELECT name, date, time, status
    FROM attendance
    ORDER BY date DESC, time DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        records=records
    )
if __name__ == "__main__":
    app.run(debug=True)