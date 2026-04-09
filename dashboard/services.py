import io
from collections import defaultdict
from decimal import Decimal

import pandas as pd
from django.db.models import Avg, Count, F, FloatField, Max, Min, Sum
from django.db.models.functions import Cast

from .models import ResultRecord, Student


GRADE_BANDS = [
    ("A+", 90),
    ("A", 80),
    ("B", 70),
    ("C", 60),
    ("D", 50),
    ("E", 40),
]


def assign_grade(percentage: float) -> str:
    for grade, cutoff in GRADE_BANDS:
        if percentage >= cutoff:
            return grade
    return "F"


def import_results_from_csv(file_obj) -> int:
    dataframe = pd.read_csv(io.BytesIO(file_obj.read()))
    dataframe.columns = [column.strip().lower() for column in dataframe.columns]

    required_columns = {
        "roll_number",
        "full_name",
        "class_name",
        "section",
        "subject",
        "exam_month",
        "exam_date",
        "marks_obtained",
        "max_marks",
    }
    missing_columns = required_columns - set(dataframe.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Missing required columns: {missing}")

    dataframe = dataframe.fillna("")
    dataframe["exam_date"] = pd.to_datetime(dataframe["exam_date"]).dt.date

    imported_rows = 0
    for row in dataframe.to_dict(orient="records"):
        student, _ = Student.objects.update_or_create(
            roll_number=str(row["roll_number"]).strip(),
            defaults={
                "full_name": str(row["full_name"]).strip(),
                "class_name": str(row["class_name"]).strip(),
                "section": str(row.get("section", "")).strip(),
                "gender": str(row.get("gender", "")).strip(),
                "admission_year": int(row["admission_year"]) if row.get("admission_year") else None,
            },
        )

        ResultRecord.objects.update_or_create(
            student=student,
            subject=str(row["subject"]).strip(),
            exam_month=str(row["exam_month"]).strip(),
            exam_date=row["exam_date"],
            defaults={
                "marks_obtained": Decimal(str(row["marks_obtained"] or 0)),
                "max_marks": Decimal(str(row["max_marks"] or 100)),
                "attendance_percentage": (
                    Decimal(str(row["attendance_percentage"]))
                    if row.get("attendance_percentage") not in ("", None)
                    else None
                ),
            },
        )
        imported_rows += 1

    return imported_rows


def build_dashboard_metrics(filters: dict | None = None) -> dict:
    filters = filters or {}
    records = ResultRecord.objects.select_related("student")

    if filters.get("exam_month"):
        records = records.filter(exam_month__iexact=filters["exam_month"])
    if filters.get("class_name"):
        records = records.filter(student__class_name__iexact=filters["class_name"])
    if filters.get("section"):
        records = records.filter(student__section__iexact=filters["section"])

    percentage_expr = Cast(F("marks_obtained"), FloatField()) * 100.0 / Cast(F("max_marks"), FloatField())
    summary = records.aggregate(
        total_students=Count("student", distinct=True),
        total_records=Count("id"),
        average_percentage=Avg(percentage_expr),
        highest_marks=Max("marks_obtained"),
        lowest_marks=Min("marks_obtained"),
        average_attendance=Avg("attendance_percentage"),
    )

    subject_performance = list(
        records.values("subject")
        .annotate(average_percentage=Avg(percentage_expr), entries=Count("id"))
        .order_by("-average_percentage")
    )

    monthly_performance = list(
        records.values("exam_month")
        .annotate(
            average_percentage=Avg(percentage_expr),
            total_marks=Sum("marks_obtained"),
            first_exam_date=Min("exam_date"),
        )
        .order_by("first_exam_date")
    )

    student_rows = defaultdict(
        lambda: {
            "student_name": "",
            "roll_number": "",
            "class_name": "",
            "section": "",
            "marks_total": 0.0,
            "max_total": 0.0,
            "subject_count": 0,
            "attendance_values": [],
        }
    )
    for record in records:
        bucket = student_rows[record.student_id]
        bucket["student_name"] = record.student.full_name
        bucket["roll_number"] = record.student.roll_number
        bucket["class_name"] = record.student.class_name
        bucket["section"] = record.student.section
        bucket["marks_total"] += float(record.marks_obtained)
        bucket["max_total"] += float(record.max_marks)
        bucket["subject_count"] += 1
        if record.attendance_percentage is not None:
            bucket["attendance_values"].append(float(record.attendance_percentage))

    top_students = []
    grade_distribution = {grade: 0 for grade, _ in GRADE_BANDS}
    grade_distribution["F"] = 0

    for row in student_rows.values():
        percentage = round((row["marks_total"] / row["max_total"]) * 100, 2) if row["max_total"] else 0
        grade = assign_grade(percentage)
        grade_distribution[grade] += 1
        top_students.append(
            {
                "student_name": row["student_name"],
                "roll_number": row["roll_number"],
                "class_name": row["class_name"],
                "section": row["section"],
                "percentage": percentage,
                "grade": grade,
                "attendance": round(sum(row["attendance_values"]) / len(row["attendance_values"]), 2)
                if row["attendance_values"]
                else None,
            }
        )

    top_students.sort(key=lambda item: item["percentage"], reverse=True)

    insights = []
    if summary["average_percentage"] is not None:
        insights.append(
            f"Average class performance is {summary['average_percentage']:.1f}% across {summary['total_records']} assessed records."
        )
    if subject_performance:
        best_subject = subject_performance[0]
        insights.append(
            f"Best performing subject is {best_subject['subject']} with an average score of {best_subject['average_percentage']:.1f}%."
        )
    if top_students:
        insights.append(
            f"Top student is {top_students[0]['student_name']} at {top_students[0]['percentage']:.1f}%."
        )

    return {
        "summary": summary,
        "subject_performance": subject_performance,
        "monthly_performance": monthly_performance,
        "top_students": top_students[:8],
        "grade_distribution": grade_distribution,
        "insights": insights,
        "available_filters": {
            "months": list(ResultRecord.objects.values_list("exam_month", flat=True).distinct().order_by("exam_month")),
            "classes": list(Student.objects.values_list("class_name", flat=True).distinct().order_by("class_name")),
            "sections": list(Student.objects.values_list("section", flat=True).distinct().order_by("section")),
        },
    }
