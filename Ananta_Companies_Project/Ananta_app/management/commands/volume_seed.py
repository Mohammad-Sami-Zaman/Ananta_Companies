
from django.core.management.base import BaseCommand, CommandError
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import transaction

from Ananta_app.models import Job, JobApplication


PLACEHOLDER_CV_PATH = "job_applications/cv/volume_test_placeholder.pdf"

VOLUME_JOB_PREFIX = "[VOLUME TEST]"
VOLUME_EMAIL_SUFFIX = "@volume-test.invalid"


def make_placeholder_pdf():
    """Create a small valid PDF for synthetic application records."""

    content = (
        b"%PDF-1.4\n"
        b"1 0 obj\n"
        b"<< /Type /Catalog /Pages 2 0 R >>\n"
        b"endobj\n"
        b"2 0 obj\n"
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>\n"
        b"endobj\n"
        b"3 0 obj\n"
        b"<< /Type /Page /Parent 2 0 R "
        b"/MediaBox [0 0 300 200] /Resources << >> "
        b"/Contents 4 0 R >>\n"
        b"endobj\n"
        b"4 0 obj\n"
        b"<< /Length 0 >>\n"
        b"stream\n"
        b"\nendstream\n"
        b"endobj\n"
        b"xref\n"
        b"0 5\n"
        b"0000000000 65535 f \n"
        b"0000000009 00000 n \n"
        b"0000000058 00000 n \n"
        b"0000000115 00000 n \n"
        b"0000000241 00000 n \n"
        b"trailer\n"
        b"<< /Size 5 /Root 1 0 R >>\n"
        b"startxref\n"
        b"289\n"
        b"%%EOF\n"
    )

    return content


class Command(BaseCommand):
    help = "Generate synthetic job and application records for volume testing."

    def add_arguments(self, parser):
        parser.add_argument(
            "--jobs",
            type=int,
            default=0,
            help="Number of synthetic job records to create.",
        )

        parser.add_argument(
            "--applications",
            type=int,
            default=0,
            help="Number of synthetic application records to create.",
        )

        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing synthetic volume-test records first.",
        )

    def handle(self, *args, **options):
        job_count = options["jobs"]
        application_count = options["applications"]
        reset = options["reset"]

        if job_count < 0 or application_count < 0:
            raise CommandError("Record counts cannot be negative.")

        if job_count == 0 and application_count == 0:
            raise CommandError(
                "Specify --jobs, --applications, or both."
            )

        if application_count > 0 and job_count == 0 and not reset:
            existing_job = Job.objects.filter(
                title__startswith=VOLUME_JOB_PREFIX
            ).first()

            if existing_job is None:
                raise CommandError(
                    "Application generation requires at least one "
                    "volume-test job. Run with --jobs 1 first."
                )

        with transaction.atomic():

            if reset:
                self.stdout.write(
                    "Removing previous synthetic volume-test records..."
                )

                JobApplication.objects.filter(
                    email__endswith=VOLUME_EMAIL_SUFFIX
                ).delete()

                Job.objects.filter(
                    title__startswith=VOLUME_JOB_PREFIX
                ).delete()

            # -------------------------------------------------
            # CREATE JOB RECORDS
            # -------------------------------------------------

            if job_count > 0:
                self.stdout.write(
                    f"Creating {job_count:,} synthetic jobs..."
                )

                jobs_to_create = []

                for i in range(1, job_count + 1):
                    jobs_to_create.append(
                        Job(
                            title=f"{VOLUME_JOB_PREFIX} Software Engineer {i}",
                            department="IT",
                            location="Dhaka",
                            employment_type="full_time",
                            vacancy=2,
                            salary="Negotiable",
                            description=(
                                f"Synthetic volume testing job description {i}. "
                                "This record is created for database performance "
                                "testing only."
                            ),
                            requirements=(
                                "Synthetic testing requirement. "
                                "Python and Django knowledge."
                            ),
                            deadline=None,
                        )
                    )

                Job.objects.bulk_create(
                    jobs_to_create,
                    batch_size=1000,
                )

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Created {job_count:,} job records."
                    )
                )

            # -------------------------------------------------
            # CREATE ONE SHARED PLACEHOLDER CV
            # -------------------------------------------------

            if application_count > 0:

                if not default_storage.exists(PLACEHOLDER_CV_PATH):
                    default_storage.save(
                        PLACEHOLDER_CV_PATH,
                        ContentFile(make_placeholder_pdf()),
                    )

                volume_job = Job.objects.filter(
                    title__startswith=VOLUME_JOB_PREFIX
                ).order_by("id").first()

                if volume_job is None:
                    raise CommandError(
                        "No volume-test job exists. "
                        "Create at least one job first."
                    )

                # -------------------------------------------------
                # CREATE APPLICATION RECORDS
                # -------------------------------------------------

                self.stdout.write(
                    f"Creating {application_count:,} synthetic applications..."
                )

                applications_to_create = []

                for i in range(1, application_count + 1):

                    applications_to_create.append(
                        JobApplication(
                            job=volume_job,
                            name=f"Volume Test Applicant {i}",
                            email=(
                                f"volume-test-{i}"
                                f"{VOLUME_EMAIL_SUFFIX}"
                            ),
                            phone=f"0100000{i % 100000:05d}",
                            address="Synthetic Test Address, Dhaka",
                            cover_letter=(
                                "This is a synthetic application "
                                "created for volume testing."
                            ),
                            cv=PLACEHOLDER_CV_PATH,
                            status="waiting",
                        )
                    )

                    if len(applications_to_create) >= 1000:
                        JobApplication.objects.bulk_create(
                            applications_to_create,
                            batch_size=1000,
                        )
                        applications_to_create.clear()

                if applications_to_create:
                    JobApplication.objects.bulk_create(
                        applications_to_create,
                        batch_size=1000,
                    )

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Created {application_count:,} application records."
                    )
                )

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("Volume data generation completed."))
        self.stdout.write(
            f"Synthetic jobs: {Job.objects.filter(title__startswith=VOLUME_JOB_PREFIX).count():,}"
        )
        self.stdout.write(
            "Synthetic applications: "
            f"{JobApplication.objects.filter(email__endswith=VOLUME_EMAIL_SUFFIX).count():,}"
        )
