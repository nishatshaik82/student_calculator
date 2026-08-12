from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)

DATABASE = "gradepro.db"


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------


def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# --------------------------------------------------
# CREATE DATABASE TABLE
# --------------------------------------------------


def initialize_database():

    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            roll_number TEXT NOT NULL,
            python REAL NOT NULL,
            data_structures REAL NOT NULL,
            dbms REAL NOT NULL,
            computer_networks REAL NOT NULL,
            operating_systems REAL NOT NULL,
            total REAL NOT NULL,
            percentage REAL NOT NULL,
            grade TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


# --------------------------------------------------
# GRADE CALCULATION
# --------------------------------------------------


def calculate_grade(marks):

    total = sum(marks.values())
    percentage = total / len(marks)

    # Student fails if any subject is below 35
    if any(mark < 35 for mark in marks.values()):
        grade = "F"
        status = "Fail"

    elif percentage >= 90:
        grade = "A+"
        status = "Pass"

    elif percentage >= 80:
        grade = "A"
        status = "Pass"

    elif percentage >= 70:
        grade = "B"
        status = "Pass"

    elif percentage >= 60:
        grade = "C"
        status = "Pass"

    elif percentage >= 50:
        grade = "D"
        status = "Pass"

    else:
        grade = "F"
        status = "Fail"

    return total, percentage, grade, status


# --------------------------------------------------
# PERFORMANCE ANALYSIS
# --------------------------------------------------


def analyze_performance(marks, percentage):

    highest_subject = max(marks, key=marks.get)
    lowest_subject = min(marks, key=marks.get)

    if percentage >= 90:
        level = "Outstanding"
        feedback = "Excellent performance! Keep maintaining this consistency."

    elif percentage >= 80:
        level = "Excellent"
        feedback = (
            "Very strong performance. A little more effort can take you to the top."
        )

    elif percentage >= 70:
        level = "Very Good"
        feedback = "Good performance. Focus on weaker subjects for further improvement."

    elif percentage >= 60:
        level = "Good"
        feedback = "You are doing well. Regular practice can improve your score."

    elif percentage >= 50:
        level = "Average"
        feedback = "You have potential. Focus on concepts and practice regularly."

    else:
        level = "Needs Improvement"
        feedback = "Don't give up. Identify weak subjects and create a study plan."

    return highest_subject, lowest_subject, level, feedback


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------


@app.route("/")
def home():

    return render_template("index.html")


# --------------------------------------------------
# CALCULATE RESULT
# --------------------------------------------------


@app.route("/calculate", methods=["POST"])
def calculate():

    student_name = request.form["student_name"].strip()
    roll_number = request.form["roll_number"].strip()

    marks = {
        "Python": float(request.form["python"]),
        "Data Structures": float(request.form["data_structures"]),
        "DBMS": float(request.form["dbms"]),
        "Computer Networks": float(request.form["computer_networks"]),
        "Operating Systems": float(request.form["operating_systems"]),
    }

    # Validate marks
    for mark in marks.values():

        if mark < 0 or mark > 100:

            return render_template(
                "index.html", error="Marks must be between 0 and 100."
            )

    total, percentage, grade, status = calculate_grade(marks)

    highest_subject, lowest_subject, level, feedback = analyze_performance(
        marks, percentage
    )

    # Save result
    connection = get_db_connection()

    connection.execute(
        """
        INSERT INTO results (
            student_name,
            roll_number,
            python,
            data_structures,
            dbms,
            computer_networks,
            operating_systems,
            total,
            percentage,
            grade,
            status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        (
            student_name,
            roll_number,
            marks["Python"],
            marks["Data Structures"],
            marks["DBMS"],
            marks["Computer Networks"],
            marks["Operating Systems"],
            total,
            percentage,
            grade,
            status,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )

    connection.commit()
    connection.close()

    return render_template(
        "result.html",
        student_name=student_name,
        roll_number=roll_number,
        marks=marks,
        total=total,
        percentage=percentage,
        grade=grade,
        status=status,
        highest_subject=highest_subject,
        lowest_subject=lowest_subject,
        level=level,
        feedback=feedback,
    )


# --------------------------------------------------
# HISTORY PAGE
# --------------------------------------------------


@app.route("/history")
def history():

    connection = get_db_connection()

    results = connection.execute("""
        SELECT *
        FROM results
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return render_template("history.html", results=results)


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

# Initialize database when the application starts
initialize_database()

if __name__ == "__main__":
    app.run(debug=True)
