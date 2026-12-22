from pathlib import Path
import sqlite3
from datetime import date

from flask import Flask, flash, g, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "data" / "student_performance.db"
SUBJECTS = ["Mathematics", "Science", "English", "Computer Science", "Social Science"]

app = Flask(__name__)
app.config["SECRET_KEY"] = "development-key-change-in-production"


def get_db():
    if "db" not in g:
        DATABASE.parent.mkdir(exist_ok=True)
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL UNIQUE,
            student_name TEXT NOT NULL,
            department TEXT NOT NULL,
            academic_year TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            subject TEXT NOT NULL,
            marks REAL NOT NULL CHECK(marks >= 0 AND marks <= 100),
            attendance REAL NOT NULL CHECK(attendance >= 0 AND attendance <= 100),
            assessment_date TEXT NOT NULL,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        );
        """
    )
    db.commit()


def seed_data():
    db = get_db()
    if db.execute("SELECT COUNT(*) FROM students").fetchone()[0]:
        return
    students = [
        ("STU001", "Aarav Kumar", "AI & Data Science", "2026"),
        ("STU002", "Diya Raj", "AI & Data Science", "2026"),
        ("STU003", "Kavin S", "Computer Science", "2026"),
    ]
    db.executemany("INSERT INTO students(student_id, student_name, department, academic_year) VALUES (?, ?, ?, ?)", students)
    marks = {
        "STU001": [82, 76, 88, 91, 79],
        "STU002": [68, 74, 70, 72, 65],
        "STU003": [55, 62, 58, 64, 60],
    }
    for student_id, values in marks.items():
        db.executemany(
            "INSERT INTO performance(student_id, subject, marks, attendance, assessment_date) VALUES (?, ?, ?, ?, ?)",
            [(student_id, subject, mark, 88 if student_id == "STU001" else 78 if student_id == "STU002" else 68, date.today().isoformat()) for subject, mark in zip(SUBJECTS, values)],
        )
    db.commit()


def calculate_summary(student_id):
    rows = get_db().execute("SELECT subject, marks, attendance FROM performance WHERE student_id = ? ORDER BY id", (student_id,)).fetchall()
    if not rows:
        return {"records": [], "total": 0, "average": 0, "percentage": 0, "attendance": 0, "category": "No data"}
    marks = [row["marks"] for row in rows]
    attendance = sum(row["attendance"] for row in rows) / len(rows)
    average = sum(marks) / len(marks)
    category = "Excellent" if average >= 80 and attendance >= 75 else "Good" if average >= 60 and attendance >= 60 else "Needs Support"
    return {"records": rows, "total": sum(marks), "average": round(average, 2), "percentage": round(average, 2), "attendance": round(attendance, 2), "category": category}


@app.route("/")
def dashboard():
    students = get_db().execute("SELECT * FROM students ORDER BY student_name").fetchall()
    selected_id = request.args.get("student_id") or (students[0]["student_id"] if students else None)
    selected = next((student for student in students if student["student_id"] == selected_id), None)
    summary = calculate_summary(selected_id) if selected_id else calculate_summary("")
    return render_template("dashboard.html", students=students, selected=selected, summary=summary, subjects=SUBJECTS)


@app.route("/students/add", methods=["POST"])
def add_student():
    student_id = request.form.get("student_id", "").strip().upper()
    student_name = request.form.get("student_name", "").strip()
    department = request.form.get("department", "").strip()
    academic_year = request.form.get("academic_year", "").strip()
    if not all([student_id, student_name, department, academic_year]):
        flash("All student fields are required.", "error")
        return redirect(url_for("dashboard"))
    try:
        db = get_db()
        db.execute("INSERT INTO students(student_id, student_name, department, academic_year) VALUES (?, ?, ?, ?)", (student_id, student_name, department, academic_year))
        db.commit()
        flash("Student added successfully.", "success")
    except sqlite3.IntegrityError:
        flash("Student ID already exists.", "error")
    return redirect(url_for("dashboard", student_id=student_id))


@app.route("/performance/add", methods=["POST"])
def add_performance():
    student_id = request.form.get("student_id", "").strip().upper()
    errors = []
    entries = []
    for subject in SUBJECTS:
        raw_mark = request.form.get(subject, "").strip()
        if raw_mark == "":
            errors.append(f"{subject} mark is required")
            continue
        try:
            mark = float(raw_mark)
            if not 0 <= mark <= 100:
                raise ValueError
            entries.append((subject, mark))
        except ValueError:
            errors.append(f"{subject} mark must be between 0 and 100")
    try:
        attendance = float(request.form.get("attendance", ""))
        if not 0 <= attendance <= 100:
            raise ValueError
    except ValueError:
        errors.append("Attendance must be between 0 and 100")
        attendance = 0
    if errors:
        for error in errors:
            flash(error, "error")
        return redirect(url_for("dashboard", student_id=student_id))
    db = get_db()
    db.execute("DELETE FROM performance WHERE student_id = ?", (student_id,))
    db.executemany("INSERT INTO performance(student_id, subject, marks, attendance, assessment_date) VALUES (?, ?, ?, ?, ?)", [(student_id, subject, mark, attendance, date.today().isoformat()) for subject, mark in entries])
    db.commit()
    flash("Performance record saved.", "success")
    return redirect(url_for("dashboard", student_id=student_id))


with app.app_context():
    init_db()
    seed_data()

if __name__ == "__main__":
    app.run(debug=True)
