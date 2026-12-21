import os
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand
from home.models import Student


class Command(BaseCommand):
    help = "Attach demo photos and resumes to students"

    def handle(self, *args, **kwargs):

        students = Student.objects.all().order_by("id")

        profile_folder = os.path.join(
            settings.MEDIA_ROOT, "profiles"
        )

        resume_folder = os.path.join(
            settings.MEDIA_ROOT, "resumes"
        )

        os.makedirs(profile_folder, exist_ok=True)
        os.makedirs(resume_folder, exist_ok=True)

        source_profiles = os.path.join(
            settings.BASE_DIR, "profiles"
        )

        source_resumes = os.path.join(
            settings.BASE_DIR, "resumes"
        )

        for index, student in enumerate(students, start=1):

            photo_name = f"student_{index:03d}.jpg"
            resume_name = f"student_{index:03d}.pdf"

            photo_source = os.path.join(
                source_profiles, photo_name
            )
            resume_source = os.path.join(
                source_resumes, resume_name
            )

            if os.path.exists(photo_source):
                shutil.copy2(
                    photo_source,
                    os.path.join(profile_folder, photo_name)
                )
                student.profile_photo = f"profiles/{photo_name}"

            if os.path.exists(resume_source):
                shutil.copy2(
                    resume_source,
                    os.path.join(resume_folder, resume_name)
                )
                student.resume = f"resumes/{resume_name}"

            student.save()

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully attached assets to {students.count()} students!"
            )
        )