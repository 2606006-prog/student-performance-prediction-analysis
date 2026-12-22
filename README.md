# Student Performance Prediction and Analysis System

A Flask + SQLite academic dashboard based on the supplied mini-project report. The prototype stores student records, calculates totals and averages, displays subject-wise marks, tracks attendance, and returns an **indicative** performance category.

## Features

- Add student details and academic records.
- Validate marks and attendance values from 0 to 100.
- Calculate total marks, average, percentage, and average attendance.
- Visualise subject-wise marks with Chart.js.
- Categorise a record as Excellent, Good, or Needs Support using transparent rule-based logic.
- Store data locally in SQLite.
- Seed the app with synthetic sample records for demonstration.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000> in a browser. The SQLite database is created automatically at `data/student_performance.db`.

## Project structure

```text
app.py                         Flask routes, database, analysis logic
 templates/dashboard.html      Dashboard UI
 static/style.css              Responsive styling
 data/sample_students.csv      Synthetic sample dataset
 Student_Performance_...pdf    Original mini-project report
```

## Responsible use

This project is an academic prototype. Use synthetic or authorised data only. The performance category is an indicative summary and must not be used as the sole basis for academic decisions. For real deployments, add authentication, access control, secure secret management, audit logs, stronger database constraints, and model evaluation using an approved representative dataset.

## Report

The original report is included as `Student_Performance_Analysis_Mini_Project.pdf`.
