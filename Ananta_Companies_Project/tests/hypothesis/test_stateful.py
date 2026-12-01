
import pytest

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.urls import reverse

from hypothesis import given, settings, strategies as st
from hypothesis.stateful import (
    RuleBasedStateMachine,
    initialize,
    invariant,
    rule,
)

from Ananta_app.models import Job, JobApplication
from Ananta_app.forms import JobApplicationForm


# =========================================================
# COMMON TEST HELPERS
# =========================================================

VALID_STATUSES = [
    "waiting",
    "shortlisted",
    "rejected",
]


def create_test_job(title="Test Software Engineer"):

    return Job.objects.create(
        title=title,
        department="IT",
        location="Dhaka",
        employment_type="full_time",
        vacancy=2,
        description="Test job description",
        requirements="Test job requirements",
    )


def create_test_application(job, email="test@example.com"):

    return JobApplication.objects.create(
        job=job,
        name="Sami Zaman",
        email=email,
        phone="01712345678",
        address="Dhaka, Bangladesh",
        cover_letter="I am interested in this position.",
        cv="test_cvs/test_resume.pdf",
        status="waiting",
    )


def valid_application_form(email):

    return JobApplicationForm(
        data={
            "name": "Sami Zaman",
            "email": email,
            "phone": "01712345678",
            "address": "Dhaka, Bangladesh",
            "cover_letter": "I am interested in this position.",
        },
        files={
            "cv": SimpleUploadedFile(
                "resume.pdf",
                b"%PDF-1.4 test PDF content",
                content_type="application/pdf",
            )
        },
    )


# =========================================================
# 11.1 REPEATED FUNCTION CALLS
# Verify repeated form validation gives consistent results.
# =========================================================

@pytest.mark.django_db
@given(email=st.emails())
@settings(max_examples=30)
def test_11_1_repeated_email_normalization(email):

    normalized_results = []

    for _ in range(3):

        form = valid_application_form(
            f"  {email.upper()}  "
        )

        assert form.is_valid(), form.errors

        normalized_results.append(
            form.cleaned_data["email"]
        )

    assert normalized_results[0] == normalized_results[1]
    assert normalized_results[1] == normalized_results[2]
    assert normalized_results[0] == email.lower()


# =========================================================
# 11.2 INPUT NORMALIZATION
# Verify email is stripped and converted to lowercase.
# =========================================================

@pytest.mark.django_db
@given(email=st.emails())
@settings(max_examples=30)
def test_11_2_email_input_normalization(email):

    form = valid_application_form(
        f"  {email.upper()}  "
    )

    assert form.is_valid(), form.errors

    normalized_email = form.cleaned_data["email"]

    assert normalized_email == email.lower()
    assert normalized_email == normalized_email.strip()
    assert normalized_email == normalized_email.lower()


# =========================================================
# 11.3 IDEMPOTENCY
# Verify the same application cannot be inserted twice
# for the same job and email.
# =========================================================

@pytest.mark.django_db
@given(email=st.emails())
@settings(max_examples=20)
def test_11_3_duplicate_application_idempotency(email):

    job = create_test_job()

    create_test_application(
        job=job,
        email=email.lower(),
    )

    initial_count = JobApplication.objects.filter(
        job=job
    ).count()

    with pytest.raises(IntegrityError):

        with transaction.atomic():

            create_test_application(
                job=job,
                email=email.upper(),
            )

    final_count = JobApplication.objects.filter(
        job=job
    ).count()

    assert final_count == initial_count == 1


# =========================================================
# 11.4 CREATE-UPDATE-DELETE SEQUENCE
# Verify complete CRUD sequence.
# =========================================================

@pytest.mark.django_db
def test_11_4_create_update_delete_sequence():

    # CREATE JOB
    job = create_test_job()

    assert Job.objects.filter(id=job.id).exists()

    # CREATE APPLICATION
    application = create_test_application(job)

    assert JobApplication.objects.filter(
        id=application.id
    ).exists()

    assert application.job_id == job.id

    # UPDATE APPLICATION
    application.status = "shortlisted"
    application.save()

    application.refresh_from_db()

    assert application.status == "shortlisted"

    # UPDATE JOB
    job.title = "Senior Software Engineer"
    job.save()

    job.refresh_from_db()

    assert job.title == "Senior Software Engineer"

    # DELETE APPLICATION
    application_id = application.id

    application.delete()

    assert not JobApplication.objects.filter(
        id=application_id
    ).exists()

    # DELETE JOB
    job_id = job.id

    job.delete()

    assert not Job.objects.filter(
        id=job_id
    ).exists()


# =========================================================
# 11.5 RANDOM OPERATION SEQUENCES
# Hypothesis RuleBasedStateMachine
# =========================================================

class JobApplicationStateMachine(RuleBasedStateMachine):

    # IMPORTANT:
    # Do not name this method setup_state.
    # That name conflicts with Hypothesis internals.

    @initialize()
    def initialize_state(self):

        self.job = create_test_job(
            title="State Machine Test Job"
        )

        self.created_application_ids = set()

    # -----------------------------------------------------
    # RANDOM OPERATION 1: CREATE APPLICATION
    # -----------------------------------------------------

    @rule(email=st.emails())
    def create_application(self, email):

        normalized_email = email.lower()

        # Avoid duplicate emails for the same job.
        if JobApplication.objects.filter(
            job=self.job,
            email__iexact=normalized_email,
        ).exists():

            return

        application = create_test_application(
            job=self.job,
            email=normalized_email,
        )

        self.created_application_ids.add(
            application.id
        )

    # -----------------------------------------------------
    # RANDOM OPERATION 2: UPDATE APPLICATION STATUS
    # -----------------------------------------------------

    @rule(status=st.sampled_from(VALID_STATUSES))
    def update_application_status(self, status):

        application = (
            JobApplication.objects.filter(
                job=self.job
            ).first()
        )

        if application is None:
            return

        application.status = status
        application.save()

        application.refresh_from_db()

        assert application.status == status

    # -----------------------------------------------------
    # RANDOM OPERATION 3: DELETE APPLICATION
    # -----------------------------------------------------

    @rule()
    def delete_application(self):

        application = (
            JobApplication.objects.filter(
                job=self.job
            ).first()
        )

        if application is not None:

            application_id = application.id

            application.delete()

            assert not JobApplication.objects.filter(
                id=application_id
            ).exists()

    # -----------------------------------------------------
    # RANDOM OPERATION 4: UPDATE JOB TITLE
    # -----------------------------------------------------

    @rule()
    def update_job_title(self):

        self.job.title = "Updated Job Title"
        self.job.save()

        self.job.refresh_from_db()

        assert self.job.title == "Updated Job Title"

    # -----------------------------------------------------
    # INVARIANT 1: APPLICATION RELATIONSHIP
    # -----------------------------------------------------

    @invariant()
    def all_applications_belong_to_existing_job(self):

        applications = JobApplication.objects.filter(
            job=self.job
        )

        for application in applications:

            assert application.job_id == self.job.id

            assert Job.objects.filter(
                id=application.job_id
            ).exists()

    # -----------------------------------------------------
    # INVARIANT 2: VALID APPLICATION STATUS
    # -----------------------------------------------------

    @invariant()
    def all_application_statuses_are_valid(self):

        applications = JobApplication.objects.filter(
            job=self.job
        )

        for application in applications:

            assert application.status in VALID_STATUSES

    # -----------------------------------------------------
    # CLEANUP
    # -----------------------------------------------------

    def teardown(self):

        self.job.delete()


# Generate pytest-compatible state-machine test.
TestJobApplicationStateMachine = (
    JobApplicationStateMachine.TestCase
)

TestJobApplicationStateMachine.settings = settings(
    max_examples=10,
    stateful_step_count=20,
)


# =========================================================
# 11.6 STATE TRANSITION RULES
# Verify only permitted status values are accepted.
# =========================================================

@pytest.mark.django_db
@pytest.mark.parametrize(
    "status",
    VALID_STATUSES,
)
def test_11_6_valid_application_status_transitions(
    client,
    status,
):

    User = get_user_model()

    admin = User.objects.create_user(
        username="stateful_admin",
        password="TestPassword123!",
        is_staff=True,
        is_active=True,
    )

    job = create_test_job()

    application = create_test_application(job)

    client.force_login(admin)

    response = client.post(
        reverse(
            "admin_update_application_status",
            kwargs={
                "application_id": application.id
            },
        ),
        {
            "status": status
        },
    )

    assert response.status_code == 302

    application.refresh_from_db()

    assert application.status == status


@pytest.mark.django_db
@pytest.mark.parametrize(
    "invalid_status",
    [
        "pending",
        "approved",
        "cancelled",
        "invalid",
        "",
    ],
)
def test_11_6_invalid_application_status_is_rejected(
    client,
    invalid_status,
):

    User = get_user_model()

    admin = User.objects.create_user(
        username="stateful_admin",
        password="TestPassword123!",
        is_staff=True,
        is_active=True,
    )

    job = create_test_job()

    application = create_test_application(job)

    original_status = application.status

    client.force_login(admin)

    response = client.post(
        reverse(
            "admin_update_application_status",
            kwargs={
                "application_id": application.id
            },
        ),
        {
            "status": invalid_status
        },
    )

    assert response.status_code == 302

    application.refresh_from_db()

    assert application.status == original_status


# =========================================================
# 11.7 DATA CONSISTENCY
# Verify related job and application records.
# =========================================================

@pytest.mark.django_db
@given(
    application_count=st.integers(
        min_value=1,
        max_value=20
    )
)
@settings(max_examples=20)
def test_11_7_job_application_relationship_consistency(
    application_count,
):

    job = create_test_job()

    for number in range(application_count):

        create_test_application(
            job=job,
            email=f"applicant{number}@example.com",
        )

    applications = JobApplication.objects.filter(
        job=job
    )

    assert applications.count() == application_count

    for application in applications:

        assert application.job_id == job.id

        assert Job.objects.filter(
            id=application.job_id
        ).exists()

        assert application.job.title == job.title


# =========================================================
# 11.8 INVARIANT CHECKING
# Verify business rules remain true after operations.
# =========================================================

@pytest.mark.django_db
def test_11_8_application_business_invariants():

    job = create_test_job()

    first_application = create_test_application(
        job,
        "first@example.com",
    )

    second_application = create_test_application(
        job,
        "second@example.com",
    )

    # INVARIANT 1:
    # All applications must reference the same existing job.

    assert JobApplication.objects.filter(
        job=job
    ).count() == 2

    # INVARIANT 2:
    # Newly created applications start as waiting.

    assert first_application.status == "waiting"
    assert second_application.status == "waiting"

    # UPDATE FIRST APPLICATION.

    first_application.status = "shortlisted"
    first_application.save()

    # INVARIANT 3:
    # Updating one application must not change another.

    first_application.refresh_from_db()
    second_application.refresh_from_db()

    assert first_application.status == "shortlisted"
    assert second_application.status == "waiting"

    # INVARIANT 4:
    # Deleting one application must not delete the job
    # or its other applications.

    first_application_id = first_application.id

    first_application.delete()

    assert not JobApplication.objects.filter(
        id=first_application_id
    ).exists()

    assert Job.objects.filter(id=job.id).exists()

    assert JobApplication.objects.filter(
        id=second_application.id
    ).exists()

    assert JobApplication.objects.filter(
        job=job
    ).count() == 1

    # INVARIANT 5:
    # Deleting the job must cascade to its applications.

    second_application_id = second_application.id
    job_id = job.id

    job.delete()

    assert not Job.objects.filter(
        id=job_id
    ).exists()

    assert not JobApplication.objects.filter(
        id=second_application_id
    ).exists()


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

pytestmark = pytest.mark.django_db(transaction=True)
