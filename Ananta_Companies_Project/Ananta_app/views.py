
import hashlib
import mimetypes
from pathlib import PurePosixPath

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import user_passes_test
from django.core.cache import cache
from django.http import FileResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST

from Ananta_app.forms import *
from Ananta_app.models import *


# =========================================================
# ADMIN ACCESS CHECK
# =========================================================

def admin_required(view_func):

    return user_passes_test(
        lambda user:
            user.is_authenticated
            and user.is_active
            and user.is_staff,
        login_url='admin_login'
    )(view_func)


# =========================================================
# ADMIN LOGIN RATE LIMIT CONFIGURATION
# =========================================================

LOGIN_MAX_ATTEMPTS = 3

# Temporary testing duration.
# Later, you can change this to 300 (5 minutes).
LOGIN_LOCKOUT_SECONDS = 10


def get_login_rate_limit_keys(request, username):

    ip_address = request.META.get('REMOTE_ADDR', 'unknown')

    # Combine IP address and username.
    identity = f'{ip_address}:{username.strip().lower()}'

    # Hash the identity to create safe cache keys.
    identity_hash = hashlib.sha256(
        identity.encode('utf-8')
    ).hexdigest()

    attempt_key = f'admin_login_attempts_{identity_hash}'
    lock_key = f'admin_login_lock_{identity_hash}'

    return attempt_key, lock_key


def register_failed_login(attempt_key, lock_key):

    # Create the counter if it does not already exist.
    cache.add(
        attempt_key,
        0,
        timeout=LOGIN_LOCKOUT_SECONDS
    )

    try:
        attempts = cache.incr(attempt_key)

    except ValueError:
        # Counter may have expired between operations.
        cache.set(
            attempt_key,
            1,
            timeout=LOGIN_LOCKOUT_SECONDS
        )
        attempts = 1

    # Lock the login after the third failed attempt.
    if attempts >= LOGIN_MAX_ATTEMPTS:

        cache.set(
            lock_key,
            True,
            timeout=LOGIN_LOCKOUT_SECONDS
        )

        return True

    return False


# =========================================================
# ADMIN LOGIN
# =========================================================

def admin_login(request):

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        attempt_key, lock_key = get_login_rate_limit_keys(
            request,
            username
        )

        # -------------------------------------------------
        # CHECK WHETHER LOGIN IS TEMPORARILY LOCKED
        # -------------------------------------------------

        if cache.get(lock_key):

            return render(
                request,
                "auth_user/login.html",
                {
                    "error": (
                        "Too many failed login attempts. "
                        "Please wait 10 seconds before trying again."
                    )
                }
            )

        # -------------------------------------------------
        # AUTHENTICATE USER
        # -------------------------------------------------

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if (
            user is not None
            and user.is_active
            and user.is_staff
        ):

            # Successful login: reset failed attempts.
            cache.delete(attempt_key)
            cache.delete(lock_key)

            login(request, user)

            return redirect("admin_dashboard")

        # -------------------------------------------------
        # FAILED LOGIN
        # -------------------------------------------------

        locked = register_failed_login(
            attempt_key,
            lock_key
        )

        if locked:

            error_message = (
                "Too many failed login attempts. "
                "Your login has been locked for 10 seconds."
            )

        elif user is not None:

            error_message = (
                "You do not have permission to access the admin panel."
            )

        else:

            error_message = "Invalid username or password."

        return render(
            request,
            "auth_user/login.html",
            {
                "error": error_message
            }
        )

    return render(request, "auth_user/login.html")


# =========================================================
# ADMIN LOGOUT
# =========================================================

@admin_required
def admin_logout(request):

    if request.user.is_authenticated and request.user.is_staff:
        logout(request)

    return redirect('admin_dashboard')


# =========================================================
# ADMIN DASHBOARD
# =========================================================

@admin_required
def admin_dashboard(request):

    context = {
        'job_count': Job.objects.count(),
        'application_count': JobApplication.objects.count(),
        'news_count': News.objects.count(),
        'recognition_count': recognition.objects.count(),
        'activity_count': activities.objects.count(),
    }

    return render(
        request,
        'Admin/dashboard.html',
        context
    )


# =========================================================
# PUBLIC HOME PAGE
# =========================================================

def home(request):

    products = product.objects.all()
    clients = client.objects.all()
    news = News.objects.all()

    context = {
        'products': products,
        'clients': clients,
        'news': news
    }

    return render(request, 'Home/home.html', context)


def about(request):

    return render(request, 'Home/about.html')


def contact(request):

    return render(request, 'Home/contact.html')


# =========================================================
# PUBLIC RECOGNITION PAGE
# =========================================================

def recognitions_page(request):

    recognition_list = recognition.objects.all().order_by('-id')

    context = {
        'recognitions': recognition_list
    }

    return render(
        request,
        'Home/recognition.html',
        context
    )


# =========================================================
# ADMIN - MANAGE RECOGNITION
# =========================================================

@admin_required
def admin_recognition_list(request):

    recognitions = recognition.objects.all().order_by('-id')

    context = {
        'recognitions': recognitions
    }

    return render(
        request,
        'Admin/recognition_list.html',
        context
    )


# =========================================================
# ADMIN - ADD RECOGNITION
# =========================================================

@admin_required
def admin_recognition_add(request):

    if request.method == 'POST':

        form = RecognitionForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Recognition added successfully.'
            )

            return redirect('admin_recognition_list')

    else:

        form = RecognitionForm()

    context = {
        'form': form
    }

    return render(
        request,
        'Admin/recognition_form.html',
        context
    )


# =========================================================
# ADMIN - EDIT RECOGNITION
# =========================================================

@admin_required
def admin_recognition_edit(request, recognition_id):

    recognition_item = get_object_or_404(
        recognition,
        id=recognition_id
    )

    if request.method == 'POST':

        form = RecognitionForm(
            request.POST,
            request.FILES,
            instance=recognition_item
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Recognition updated successfully.'
            )

            return redirect('admin_recognition_list')

    else:

        form = RecognitionForm(
            instance=recognition_item
        )

    context = {
        'form': form,
        'recognition': recognition_item
    }

    return render(
        request,
        'Admin/recognition_form.html',
        context
    )


# =========================================================
# ADMIN - DELETE RECOGNITION
# =========================================================

@admin_required
def admin_recognition_delete(request, recognition_id):

    recognition_item = get_object_or_404(
        recognition,
        id=recognition_id
    )

    if request.method == 'POST':

        recognition_item.delete()

        messages.success(
            request,
            'Recognition deleted successfully.'
        )

        return redirect('admin_recognition_list')

    context = {
        'recognition': recognition_item
    }

    return render(
        request,
        'Admin/recognition_delete.html',
        context
    )


# =========================================================
# PUBLIC CLIENTS PAGE
# =========================================================

def clients(request):

    clients_list = client.objects.all()

    context = {
        'clients': clients_list
    }

    return render(request, 'Home/clients.html', context)


# =========================================================
# PUBLIC PRODUCT PAGES
# =========================================================

def jeans_page(request):

    jeans_list = jeans.objects.all()

    context = {
        'jeans': jeans_list
    }

    return render(request, 'Products/jeans.html', context)


def shorts_page(request):

    shorts_list = shorts.objects.all()

    context = {
        'shorts': shorts_list
    }

    return render(request, 'Products/shorts.html', context)


def kids_page(request):

    kids_list = kids.objects.all()

    context = {
        'kids': kids_list
    }

    return render(request, 'Products/kids.html', context)


def directors_page(request):

    return render(request, 'Home/directors.html')


# =========================================================
# PUBLIC ACTIVITIES PAGE
# =========================================================

def activities_page(request):

    activities_list = activities.objects.all().order_by('-id')

    context = {
        'activities': activities_list
    }

    return render(
        request,
        'Home/activities.html',
        context
    )


# =========================================================
# ADMIN - MANAGE ACTIVITIES
# =========================================================

@admin_required
def admin_activities_list(request):

    activity_list = activities.objects.all().order_by('-id')

    context = {
        'activities': activity_list
    }

    return render(
        request,
        'Admin/activities_list.html',
        context
    )


# =========================================================
# ADMIN - ADD ACTIVITY
# =========================================================

@admin_required
def admin_activities_add(request):

    if request.method == 'POST':

        form = ActivityForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Activity added successfully.'
            )

            return redirect('admin_activities_list')

    else:

        form = ActivityForm()

    context = {
        'form': form
    }

    return render(
        request,
        'Admin/activities_form.html',
        context
    )


# =========================================================
# ADMIN - EDIT ACTIVITY
# =========================================================

@admin_required
def admin_activities_edit(request, activity_id):

    activity_item = get_object_or_404(
        activities,
        id=activity_id
    )

    if request.method == 'POST':

        form = ActivityForm(
            request.POST,
            request.FILES,
            instance=activity_item
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Activity updated successfully.'
            )

            return redirect('admin_activities_list')

    else:

        form = ActivityForm(
            instance=activity_item
        )

    context = {
        'form': form,
        'activity': activity_item
    }

    return render(
        request,
        'Admin/activities_form.html',
        context
    )


# =========================================================
# ADMIN - DELETE ACTIVITY
# =========================================================

@admin_required
def admin_activities_delete(request, activity_id):

    activity_item = get_object_or_404(
        activities,
        id=activity_id
    )

    if request.method == 'POST':

        activity_item.delete()

        messages.success(
            request,
            'Activity deleted successfully.'
        )

        return redirect('admin_activities_list')

    context = {
        'activity': activity_item
    }

    return render(
        request,
        'Admin/activities_delete.html',
        context
    )


# =========================================================
# PUBLIC CSR PAGE
# =========================================================

def csr_page(request):

    return render(request, 'Home/csr.html')


# =========================================================
# PUBLIC SUB-BUSINESS PAGES
# =========================================================

def sub_bus_page(request):

    return render(request, 'Home/sub_bus.html')


def ananta_garments(request):

    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "garments"
        }
    )


def ananta_sportswear(request):

    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "sportswear"
        }
    )


def ananta_jeanswear(request):

    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "jeanswear"
        }
    )


def abm_fashions(request):

    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "abm"
        }
    )


def paradise_washing(request):

    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "pwpl"
        }
    )


def ananta_overseas(request):

    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "overseas"
        }
    )


# =========================================================
# PUBLIC MACHINES PAGE
# =========================================================

def machines_page(request):

    machines_list = machines.objects.all()

    context = {
        'machines': machines_list
    }

    return render(
        request,
        'Home/machines.html',
        context
    )


# =========================================================
# PUBLIC ENVIRONMENT PAGE
# =========================================================

def environment_page(request):

    abm_fashion_env = ABM_Fashion_Ltd_env_Model.objects.all()
    ananta_garments_env = Ananta_Garments_Ltd_env_Model.objects.all()
    ananta_jeanswear_env = Ananta_Jeanwear_Ltd_env_Model.objects.all()
    paradise_washing_env = Paradise_Washing_Plant_Ltd_env_Model.objects.all()

    context = {
        'abm_fashion_env': abm_fashion_env,
        'ananta_garments_env': ananta_garments_env,
        'ananta_jeanswear_env': ananta_jeanswear_env,
        'paradise_washing_env': paradise_washing_env
    }

    return render(
        request,
        'Compliance/environment.html',
        context
    )


# =========================================================
# PUBLIC SOCIAL PAGE
# =========================================================

def social_page(request):

    abm_fashion_soc = ABM_Fashion_Ltd_Social_Model.objects.all()
    ananta_garments_soc = Ananta_Garments_Ltd_Social_Model.objects.all()
    ananta_jeanswear_soc = Ananta_Jeanwear_Ltd_Social_Model.objects.all()
    paradise_washing_soc = Paradise_Washing_Plant_Ltd_Social_Model.objects.all()

    context = {
        'abm_fashion_soc': abm_fashion_soc,
        'ananta_garments_soc': ananta_garments_soc,
        'ananta_jeanswear_soc': ananta_jeanswear_soc,
        'paradise_washing_soc': paradise_washing_soc
    }

    return render(
        request,
        'Compliance/social.html',
        context
    )


# =========================================================
# PUBLIC SAFETY PAGE
# =========================================================

def safety_page(request):

    return render(request, 'Compliance/safety.html')


# =========================================================
# PUBLIC JOBS
# =========================================================

def jobs(request):

    job_list = Job.objects.all().order_by('-created_at')

    context = {
        'jobs': job_list
    }

    return render(
        request,
        'Home/jobs.html',
        context
    )


def job_detail(request, job_id):

    job = get_object_or_404(
        Job,
        id=job_id
    )

    context = {
        'job': job
    }

    return render(
        request,
        'Home/job_detail.html',
        context
    )


# =========================================================
# PUBLIC JOB APPLICATION
# =========================================================

def apply_job(request, job_id):

    job = get_object_or_404(
        Job,
        id=job_id
    )

    # Check whether this email has already applied
    # for this particular job.
    if request.method == 'POST':

        email = request.POST.get(
            'email',
            ''
        ).strip().lower()

        already_applied = JobApplication.objects.filter(
            job=job,
            email__iexact=email
        ).exists()

        if already_applied:

            messages.error(
                request,
                'You have already applied for this job.'
            )

            return redirect(
                'job_detail',
                job_id=job.id
            )

        form = JobApplicationForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            application = form.save(commit=False)

            # Connect application with the selected job.
            application.job = job

            # The model's private storage saves the CV
            # outside the public MEDIA_ROOT.
            application.save()

            messages.success(
                request,
                'Your application has been submitted successfully.'
            )

            return redirect(
                'job_detail',
                job_id=job.id
            )

    else:

        form = JobApplicationForm()

    context = {
        'job': job,
        'form': form
    }

    return render(
        request,
        'Home/apply_job.html',
        context
    )


# =========================================================
# ADMIN - JOB MANAGEMENT
# =========================================================

@admin_required
def admin_jobs(request):

    job_list = Job.objects.all().order_by('-created_at')

    context = {
        'jobs': job_list
    }

    return render(
        request,
        'Admin/jobs.html',
        context
    )


@admin_required
def admin_add_job(request):

    if request.method == 'POST':

        form = JobForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Job posted successfully.'
            )

            return redirect('admin_jobs')

    else:

        form = JobForm()

    context = {
        'form': form
    }

    return render(
        request,
        'Admin/add_job.html',
        context
    )


@admin_required
def admin_edit_job(request, job_id):

    job = get_object_or_404(
        Job,
        id=job_id
    )

    if request.method == 'POST':

        form = JobForm(
            request.POST,
            instance=job
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Job updated successfully.'
            )

            return redirect('admin_jobs')

    else:

        form = JobForm(instance=job)

    context = {
        'form': form,
        'job': job
    }

    return render(
        request,
        'Admin/edit_job.html',
        context
    )


@admin_required
def admin_delete_job(request, job_id):

    job = get_object_or_404(
        Job,
        id=job_id
    )

    if request.method == 'POST':

        job.delete()

        messages.success(
            request,
            'Job deleted successfully.'
        )

    return redirect('admin_jobs')


# =========================================================
# ADMIN - JOB APPLICATIONS
# =========================================================

@admin_required
def admin_applications(request):

    applications = JobApplication.objects.all().select_related(
        'job'
    ).order_by('-applied_at')

    context = {
        'applications': applications
    }

    return render(
        request,
        'Admin/applications.html',
        context
    )


@admin_required
def admin_application_detail(request, application_id):

    application = get_object_or_404(
        JobApplication,
        id=application_id
    )

    context = {
        'application': application
    }

    return render(
        request,
        'Admin/application_detail.html',
        context
    )


# =========================================================
# ADMIN - SECURE CV VIEW / DOWNLOAD
# =========================================================

@admin_required
def admin_application_cv(request, application_id):

    application = get_object_or_404(
        JobApplication,
        id=application_id
    )

    # -----------------------------------------------------
    # CHECK WHETHER A CV EXISTS
    # -----------------------------------------------------

    if not application.cv:
        raise Http404("CV not found.")

    # -----------------------------------------------------
    # GET THE PRIVATE STORAGE AND FILE NAME
    # -----------------------------------------------------

    cv_storage = application.cv.storage
    cv_name = application.cv.name

    # -----------------------------------------------------
    # CHECK WHETHER THE FILE EXISTS
    # -----------------------------------------------------

    if not cv_storage.exists(cv_name):
        raise Http404("CV file not found.")

    # -----------------------------------------------------
    # OPEN THE FILE THROUGH STORAGE
    # -----------------------------------------------------

    try:

        cv_file = cv_storage.open(
            cv_name,
            "rb"
        )

    except (FileNotFoundError, OSError):

        raise Http404(
            "CV file could not be opened."
        )

    # -----------------------------------------------------
    # GET THE ORIGINAL FILE NAME AND EXTENSION
    # -----------------------------------------------------

    filename = PurePosixPath(cv_name).name

    extension = PurePosixPath(
        filename
    ).suffix.lower()

    # -----------------------------------------------------
    # DETERMINE CONTENT TYPE
    # -----------------------------------------------------

    content_type, _ = mimetypes.guess_type(
        filename
    )

    if not content_type:

        content_type = "application/octet-stream"

    # -----------------------------------------------------
    # SERVE PDF INLINE
    # DOWNLOAD OTHER DOCUMENT TYPES
    # -----------------------------------------------------

    response = FileResponse(
        cv_file,
        content_type=content_type,
        as_attachment=(extension != ".pdf"),
        filename=filename
    )

    # -----------------------------------------------------
    # SECURITY RESPONSE HEADERS
    # -----------------------------------------------------

    response["X-Content-Type-Options"] = "nosniff"

    response["Cache-Control"] = (
        "private, no-store, no-cache, must-revalidate"
    )

    response["Pragma"] = "no-cache"

    response["Expires"] = "0"

    return response


# =========================================================
# ADMIN - UPDATE APPLICATION STATUS
# =========================================================

@admin_required
def admin_update_application_status(
    request,
    application_id
):

    application = get_object_or_404(
        JobApplication,
        id=application_id
    )

    if request.method == 'POST':

        status = request.POST.get('status')

        if status in dict(JobApplication.STATUS_CHOICES):

            application.status = status

            application.save()

            messages.success(
                request,
                'Application status updated successfully.'
            )

    return redirect(
        'admin_application_detail',
        application_id=application.id
    )


# =========================================================
# ADMIN - DELETE JOB APPLICATION
# =========================================================

@admin_required
@require_POST
def admin_delete_application(request, application_id):

    application = get_object_or_404(
        JobApplication,
        id=application_id
    )

    # Delete the uploaded CV file from its storage.
    if application.cv:

        application.cv.delete(save=False)

    # Delete the application from the database.
    application.delete()

    messages.success(
        request,
        'Application deleted successfully.'
    )

    return redirect('admin_applications')


# =========================================================
# PUBLIC GLANCE PAGE
# =========================================================

def glance_page(request):

    return render(
        request,
        "Home/glance.html"
    )


# =========================================================
# PUBLIC NEWS PAGE
# =========================================================

def news_page(request):

    news_list = News.objects.all().order_by('-id')

    context = {
        'news': news_list
    }

    return render(
        request,
        'Home/news.html',
        context
    )


# =========================================================
# ADMIN - MANAGE NEWS
# =========================================================

@admin_required
def admin_news_list(request):

    news_list = News.objects.all().order_by('-id')

    context = {
        'news': news_list
    }

    return render(
        request,
        'Admin/news_list.html',
        context
    )


# =========================================================
# ADMIN - ADD NEWS
# =========================================================

@admin_required
def admin_news_add(request):

    if request.method == 'POST':

        form = NewsForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'News added successfully.'
            )

            return redirect('admin_news_list')

    else:

        form = NewsForm()

    context = {
        'form': form
    }

    return render(
        request,
        'Admin/news_form.html',
        context
    )


# =========================================================
# ADMIN - EDIT NEWS
# =========================================================

@admin_required
def admin_news_edit(request, news_id):

    news_item = get_object_or_404(
        News,
        id=news_id
    )

    if request.method == 'POST':

        form = NewsForm(
            request.POST,
            request.FILES,
            instance=news_item
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'News updated successfully.'
            )

            return redirect('admin_news_list')

    else:

        form = NewsForm(
            instance=news_item
        )

    context = {
        'form': form,
        'news': news_item
    }

    return render(
        request,
        'Admin/news_form.html',
        context
    )


# =========================================================
# ADMIN - DELETE NEWS
# =========================================================

@admin_required
def admin_news_delete(request, news_id):

    news_item = get_object_or_404(
        News,
        id=news_id
    )

    if request.method == 'POST':

        news_item.delete()

        messages.success(
            request,
            'News deleted successfully.'
        )

        return redirect('admin_news_list')

    context = {
        'news': news_item
    }

    return render(
        request,
        'Admin/news_delete.html',
        context
    )
