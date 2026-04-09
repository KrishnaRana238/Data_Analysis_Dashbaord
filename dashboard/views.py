import json

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, F, FloatField
from django.db.models.functions import Cast
from django.shortcuts import redirect, render

from .forms import DashboardFilterForm, ResultUploadForm
from .models import Student
from .services import build_dashboard_metrics, import_results_from_csv


def dashboard_home(request):
    filter_form = DashboardFilterForm(request.GET or None)
    filters = {}
    if filter_form.is_valid():
        filters = {key: value for key, value in filter_form.cleaned_data.items() if value}

    metrics = build_dashboard_metrics(filters)
    chart_data = {
        "subjects": {
            "labels": [item["subject"] for item in metrics["subject_performance"]],
            "values": [round(item["average_percentage"] or 0, 2) for item in metrics["subject_performance"]],
        },
        "months": {
            "labels": [item["exam_month"] for item in metrics["monthly_performance"]],
            "values": [round(item["average_percentage"] or 0, 2) for item in metrics["monthly_performance"]],
        },
        "grades": {
            "labels": list(metrics["grade_distribution"].keys()),
            "values": list(metrics["grade_distribution"].values()),
        },
    }

    return render(
        request,
        "dashboard/home.html",
        {
            "filter_form": filter_form,
            "metrics": metrics,
            "chart_data": json.dumps(chart_data),
        },
    )


def student_list(request):
    percentage_expr = Cast(F("results__marks_obtained"), FloatField()) * 100.0 / Cast(
        F("results__max_marks"), FloatField()
    )
    students = (
        Student.objects.annotate(
            subject_count=Count("results", distinct=True),
            average_percentage=Avg(percentage_expr),
            average_attendance=Avg("results__attendance_percentage"),
        )
        .order_by("-average_percentage", "roll_number")
    )
    paginator = Paginator(students, 12)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "dashboard/students.html", {"page": page})


def upload_results(request):
    form = ResultUploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        try:
            row_count = import_results_from_csv(form.cleaned_data["csv_file"])
        except Exception as exc:
            messages.error(request, f"Upload failed: {exc}")
        else:
            messages.success(request, f"{row_count} result rows imported successfully.")
            return redirect("dashboard:home")

    return render(request, "dashboard/upload.html", {"form": form})
