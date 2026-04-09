from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Student(models.Model):
    roll_number = models.CharField(max_length=30, unique=True)
    full_name = models.CharField(max_length=120)
    class_name = models.CharField(max_length=30)
    section = models.CharField(max_length=10, blank=True)
    gender = models.CharField(max_length=20, blank=True)
    admission_year = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["roll_number"]

    def __str__(self) -> str:
        return f"{self.roll_number} - {self.full_name}"


class ResultRecord(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="results")
    subject = models.CharField(max_length=80)
    exam_month = models.CharField(max_length=30)
    exam_date = models.DateField()
    marks_obtained = models.DecimalField(max_digits=6, decimal_places=2)
    max_marks = models.DecimalField(max_digits=6, decimal_places=2, default=100)
    attendance_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["exam_date", "student__roll_number", "subject"]
        unique_together = ("student", "subject", "exam_month", "exam_date")

    def __str__(self) -> str:
        return f"{self.student.roll_number} - {self.subject} - {self.exam_month}"

    @property
    def percentage(self) -> float:
        if not self.max_marks:
            return 0
        return round(float(self.marks_obtained) / float(self.max_marks) * 100, 2)

