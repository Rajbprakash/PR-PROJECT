import os
import colorsys

from django.core.management.base import BaseCommand
from django.conf import settings

from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas

from home.models import Student


class Command(BaseCommand):

    help = "Generate demo resumes and profile photos for students"

    def handle(self, *args, **kwargs):

        media = settings.MEDIA_ROOT

        resume_folder = os.path.join(media, "resumes")
        photo_folder = os.path.join(media, "profiles")

        os.makedirs(resume_folder, exist_ok=True)
        os.makedirs(photo_folder, exist_ok=True)

        students = Student.objects.order_by('id')[:150]

        count = 0

        for student in students:

            safe_name = f"student_{student.id}"

            # 1. Generate Resume PDF
            if not student.resume:

                pdf_path = os.path.join(
                    resume_folder,
                    safe_name + ".pdf"
                )

                pdf = canvas.Canvas(pdf_path)

                pdf.setFont("Helvetica-Bold", 20)
                pdf.drawString(50, 790, "STUDENT RESUME")

                pdf.setFont("Helvetica-Bold", 14)
                pdf.drawString(50, 740, "Student Details")

                pdf.setFont("Helvetica", 12)
                pdf.drawString(50, 700, f"Name: {student.name}")
                pdf.drawString(50, 675, f"Email: {student.email}")
                pdf.drawString(50, 650, f"Age: {student.age}")

                pdf.drawString(50, 600, "Profile Summary")
                pdf.drawString(
                    50, 575,
                    "Sample resume generated for project demonstration."
                )

                pdf.drawString(50, 530, "Skills")
                pdf.drawString(
                    50, 505,
                    "Python, Django, HTML, CSS, JavaScript, SQL"
                )

                pdf.drawString(50, 450, "Education")
                pdf.drawString(
                    50, 425,
                    "Education details to be updated by the student."
                )

                pdf.save()

                student.resume.name = "resumes/" + safe_name + ".pdf"

            # 2. Generate Demo Profile Photo
            if not student.profile_photo:

                image_path = os.path.join(
                    photo_folder,
                    safe_name + ".png"
                )

                image = Image.new(
                    "RGB",
                    (300, 300),
                    color=(240, 240, 240)
                )

                draw = ImageDraw.Draw(image)

                hue = (student.id * 0.137) % 1
                rgb = colorsys.hsv_to_rgb(hue, 0.55, 0.8)
                bg = tuple(int(x * 255) for x in rgb)

                draw.ellipse(
                    (0, 0, 300, 300),
                    fill=bg
                )

                # Demo avatar illustration
                draw.ellipse(
                    (105, 45, 195, 135),
                    fill=(255, 220, 185)
                )

                draw.ellipse(
                    (90, 145, 210, 265),
                    fill=(40, 55, 85)
                )

                initials = student.name[:1].upper()

                draw.text(
                    (140, 270),
                    initials,
                    fill="white"
                )

                image.save(image_path)

                student.profile_photo.name = (
                    "profiles/" + safe_name + ".png"
                )

            student.save()
            count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully processed {count} students!"
            )
        )