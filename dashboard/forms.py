from django import forms


class ResultUploadForm(forms.Form):
    csv_file = forms.FileField(
        help_text="Upload a CSV with student and marks data."
    )


class DashboardFilterForm(forms.Form):
    exam_month = forms.CharField(required=False)
    class_name = forms.CharField(required=False)
    section = forms.CharField(required=False)

