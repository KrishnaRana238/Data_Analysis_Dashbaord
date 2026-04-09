from django.contrib import admin

from .models import ResultRecord, Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("roll_number", "full_name", "class_name", "section", "admission_year")
    search_fields = ("roll_number", "full_name", "class_name", "section")
    list_filter = ("class_name", "section")


@admin.register(ResultRecord)
class ResultRecordAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "exam_month", "exam_date", "marks_obtained", "max_marks")
    search_fields = ("student__roll_number", "student__full_name", "subject", "exam_month")
    list_filter = ("exam_month", "subject", "student__class_name")
