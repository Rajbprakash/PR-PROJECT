import requests
import re

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from home.models import Student


# Common Indian names for demo gender assignment
MALE_NAMES = {
    "arun", "balu", "siva", "akash", "prakash",
    "prakashraj", "kumar", "ramesh", "sathish",
    "manoj", "vimal", "dinesh", "senthil",
    "ganesh", "raj", "karthik", "surya",
    "mohan", "vijay", "ajay", "hari"
}

FEMALE_NAMES = {
    "priya", "kavitha", "deepa", "divya",
    "meena", "kavya", "lakshmi", "nisha",
    "anitha", "keerthana", "sneha", "swathi",
    "pavithra", "gayathri", "pooja", "ramya",
    "revathi", "sangeetha", "hema", "jana"
}


class Command(BaseCommand):

    help = "Add human profile photos to all students"

    def handle(self, *args, **kwargs):

        students = list(Student.objects.all().order_by("id"))

        male_students = []
        female_students = []
        unknown_students = []

        # Identify students using their names
        for student in students:

            name = re.sub(
                r"\d+", "",
                student.name.lower().strip()
            )

            first_name = name.split()[0] if name else ""

            if first_name in FEMALE_NAMES:
                female_students.append(student)

            elif first_name in MALE_NAMES:
                male_students.append(student)

            else:
                unknown_students.append(student)

        # Assign remaining names alternately
        for index, student in enumerate(unknown_students):

            if index % 2 == 0:
                male_students.append(student)
            else:
                female_students.append(student)

        self.stdout.write(
            f"Male photos: {len(male_students)}"
        )

        self.stdout.write(
            f"Female photos: {len(female_students)}"
        )

        # Download and attach photos
        groups = [
            (male_students, "male"),
            (female_students, "female")
        ]

        for student_list, gender in groups:

            if not student_list:
                continue

            response = session.get(
                "https://randomuser.me/api/",
                params={
                    "results": len(student_list),
                    "gender": gender,
                    "nat": "in"
                },
                timeout=120
            )

            response.raise_for_status()

            users = response.json()["results"]

            for student, user in zip(student_list, users):

                photo_url = user["picture"]["large"]

                photo = session.get(
                    photo_url,
                    timeout=30
                )

                photo.raise_for_status()

                filename = f"student_{student.id}.jpg"

                student.profile_photo.save(
                    filename,
                    ContentFile(photo.content),
                    save=True
                )

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Photo added: {student.name}"
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                "All student profile photos completed!"
            )
        )

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()

retry = Retry(
    total=5,
    connect=5,
    read=5,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

adapter = HTTPAdapter(max_retries=retry)

session.mount("https://", adapter)