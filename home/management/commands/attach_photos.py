from django.core.management.base import BaseCommand
from django.conf import settings
from pathlib import Path

from home.models import Student


class Command(BaseCommand):
    help = "Attach demo profile photos to students"

    def handle(self, *args, **kwargs):

        profile_folder = Path(settings.MEDIA_ROOT) / "profiles"

        if not profile_folder.exists():
            self.stdout.write(
                self.style.ERROR(
                    "media/profiles folder not found"
                )
            )
            return

        students = Student.objects.all().order_by("id")

        extensions = [".jpg", ".jpeg", ".png", ".webp"]

        updated = 0
        missing = 0

        for index, student in enumerate(students, start=1):

            photo_file = None

            for ext in extensions:
                candidate = profile_folder / f"student_{index:03d}{ext}"

                if candidate.exists():
                    photo_file = candidate
                    break

            if photo_file:
                student.profile_photo = (
                    f"profiles/{photo_file.name}"
                )
                student.save(update_fields=["profile_photo"])
                updated += 1
            else:
                missing += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Photos attached: {updated}"
            )
        )

        self.stdout.write(
            f"Photos not found: {missing}"
        )