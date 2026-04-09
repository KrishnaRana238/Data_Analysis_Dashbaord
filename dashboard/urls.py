from django.urls import path

from .views import dashboard_home, student_list, upload_results

app_name = "dashboard"

urlpatterns = [
    path("", dashboard_home, name="home"),
    path("students/", student_list, name="students"),
    path("upload/", upload_results, name="upload"),
]
