from datetime import date
from decimal import Decimal
from random import Random

from django.core.management.base import BaseCommand

from dashboard.models import ResultRecord, Student


class Command(BaseCommand):
    help = "Seed sample student result data for the dashboard."

    def handle(self, *args, **options):
        rng = Random(24)
        students_payload = [
            ("101", "Aarav Sharma", "10", "A"),
            ("102", "Diya Mehta", "10", "A"),
            ("103", "Rohan Verma", "10", "B"),
            ("104", "Anaya Singh", "10", "B"),
            ("105", "Kabir Patel", "9", "A"),
            ("106", "Ishita Gupta", "9", "A"),
            ("107", "Vivaan Nair", "9", "B"),
            ("108", "Myra Kapoor", "8", "A"),
        ]
        subjects = ["Mathematics", "Science", "English", "Social Studies", "Computer"]
        sessions = [
            ("March 2024", date(2024, 3, 18)),
            ("April 2024", date(2024, 4, 16)),
            ("May 2024", date(2024, 5, 20)),
        ]

        for roll_number, name, class_name, section in students_payload:
            student, _ = Student.objects.get_or_create(
                roll_number=roll_number,
                defaults={
                    "full_name": name,
                    "class_name": class_name,
                    "section": section,
                    "admission_year": 2021,
                },
            )
            for exam_month, exam_date in sessions:
                for subject in subjects:
                    marks = Decimal(str(rng.randint(58, 98)))
                    attendance = Decimal(str(rng.randint(82, 99)))
                    ResultRecord.objects.update_or_create(
                        student=student,
                        subject=subject,
                        exam_month=exam_month,
                        exam_date=exam_date,
                        defaults={
                            "marks_obtained": marks,
                            "max_marks": Decimal("100"),
                            "attendance_percentage": attendance,
                        },
                    )

        self.stdout.write(self.style.SUCCESS("Sample result data seeded successfully."))
