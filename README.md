# Student Result Analysis Dashboard

A Django-based student result analysis system for tracking academic performance between March 2024 and May 2024. It includes:

- student and result record management
- CSV import using Pandas
- interactive dashboard cards and charts
- subject performance and monthly trend analysis
- student leaderboard and attendance insights
- SQLite by default, with optional MySQL support through environment variables

## Features

- Dashboard with KPI cards, charts, and insight summaries
- Student list with performance and attendance averages
- CSV upload flow for importing result datasets
- Admin panel for manual data management
- Seed command for demo-ready sample data

## Project Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py seed_results
python3 manage.py runserver
```

Open `http://127.0.0.1:8000/`

## Optional MySQL Configuration

Set these variables before running migrations or the server:

```bash
export MYSQL_DATABASE=student_results
export MYSQL_USER=root
export MYSQL_PASSWORD=your_password
export MYSQL_HOST=127.0.0.1
export MYSQL_PORT=3306
```

If `MYSQL_DATABASE` is not set, the project uses SQLite automatically.

## CSV Format

Required columns:

```text
roll_number,full_name,class_name,section,subject,exam_month,exam_date,marks_obtained,max_marks
```

Optional columns:

```text
attendance_percentage,gender,admission_year
```

Example:

```csv
roll_number,full_name,class_name,section,subject,exam_month,exam_date,marks_obtained,max_marks,attendance_percentage,gender,admission_year
101,Aarav Sharma,10,A,Mathematics,March 2024,2024-03-18,88,100,95,Male,2021
```
