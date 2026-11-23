
import pytest

from Ananta_app.models import Job


@pytest.mark.django_db
def test_job_can_be_created_and_retrieved():

    # STEP 1: Create a new Job record
    job = Job.objects.create(
        title="Software Engineer",
        department="IT",
        location="Dhaka",
        employment_type="Full-time",
        vacancy=2,
        description="We are looking for a Software Engineer.",
        requirements="Python, Django and SQL knowledge."
    )

    # STEP 2: Check that the Job was saved
    assert job.id is not None

    # STEP 3: Retrieve the Job using its ID
    saved_job = Job.objects.get(id=job.id)

    # STEP 4: Verify the saved information
    assert saved_job.title == "Software Engineer"
    assert saved_job.department == "IT"
    assert saved_job.location == "Dhaka"
    assert saved_job.employment_type == "Full-time"
    assert saved_job.vacancy == 2
    assert saved_job.description == (
        "We are looking for a Software Engineer."
    )
    assert saved_job.requirements == (
        "Python, Django and SQL knowledge."
    )

    # STEP 5: Confirm that the record exists in the database
    assert Job.objects.filter(id=job.id).exists()
