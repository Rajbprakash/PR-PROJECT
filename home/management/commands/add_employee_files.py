import requests
import re
from io import BytesIO

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from reportlab.pdfgen import canvas

from home.models import Employee


MALE_NAMES = {
    "sathish", "mano", "manoj", "ramesh", "vimal",
    "dinesh", "senthil", "arun", "balu", "siva",
    "akash", "prakash", "karthik", "vijay", "raj",
    "ganesh", "naveen", "ravi", "ajay", "hari"
}

FEMALE_NAMES = {
    "priya", "kavitha", "deepa", "divya", "meena",
    "kavya", "lakshmi", "nisha", "anitha", "sneha",
    "swathi", "pooja", "ramya", "revathi", "hema"
}


class Command(BaseCommand):

    help = "Add human photos and sample resumes to employees"

    def handle(self, *args, **kwargs):

        session = requests.Session()

        retry = Retry(
            total=5,
            connect=5,
            read=5,
            backoff_factor=2,
            allowed_methods=["GET"]
        )

        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)

        employees = list(
            Employee.objects.all().order_by("id")
        )

        male_list = []
        female_list = []
        unknown_list = []

        # Identify gender using employee names
        for employee in employees:

            name = re.sub(
                r"\d+", "",
                employee.name.lower().strip()
            )

            first_name = name.split()[0] if name else ""

            if first_name in MALE_NAMES:
                male_list.append(employee)

            elif first_name in FEMALE_NAMES:
                female_list.append(employee)

            else:
                unknown_list.append(employee)

        # Assign unknown names alternately
        for index, employee in enumerate(unknown_list):

            if index % 2 == 0:
                male_list.append(employee)
            else:
                female_list.append(employee)

        self.stdout.write(
            f"Male employees: {len(male_list)}"
        )

        self.stdout.write(
            f"Female employees: {len(female_list)}"
        )

        groups = [
            (male_list, "male"),
            (female_list, "female")
        ]

        # Download profile photos
        for employee_list, gender in groups:

            missing_photos = [
                emp for emp in employee_list
                if not emp.profile_photo
            ]

            if not missing_photos:
                continue

            response = session.get(
                "https://randomuser.me/api/",
                params={
                    "results": len(missing_photos),
                    "gender": gender,
                    "nat": "in"
                },
                timeout=120
            )

            response.raise_for_status()

            users = response.json()["results"]

            for employee, user in zip(
                missing_photos, users
            ):

                photo_response = session.get(
                    user["picture"]["large"],
                    timeout=30
                )

                photo_response.raise_for_status()

                employee.profile_photo.save(
                    f"employee_{employee.id}.jpg",
                    ContentFile(photo_response.content),
                    save=True
                )

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Photo added: {employee.name}"
                    )
                )

        # Create individual sample PDF resumes
        for employee in employees:

            if employee.resume:
                continue

            pdf_buffer = BytesIO()

            pdf = canvas.Canvas(pdf_buffer)

            pdf.setTitle(
                f"{employee.name} Resume"
            )

            pdf.setFont("Helvetica-Bold", 20)
            pdf.drawString(180, 790, "RESUME")

            pdf.setFont("Helvetica", 12)

            details = [
                ("Name", employee.name),
                ("Email", getattr(employee, "email", "-")),
                ("Age", getattr(employee, "age", "-")),
                ("Department", str(
                    getattr(employee, "department", "-")
                )),
                ("Position", "Employee"),
                ("Skills", "Communication, Teamwork"),
                ("Experience", "Sample Fresher Profile")
            ]

            y = 740

            for label, value in details:

                pdf.drawString(
                    80, y, f"{label}: {value}"
                )

                y -= 35

            pdf.save()

            pdf_buffer.seek(0)

            employee.resume.save(
                f"employee_{employee.id}_resume.pdf",
                ContentFile(pdf_buffer.read()),
                save=True
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f"Resume added: {employee.name}"
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Employee photos and resumes completed!"
            )
        )