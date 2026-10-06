from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404
from Ananta_app.forms import *

# Create your views here.
from Ananta_app.models import *






def admin_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            if user.is_staff:

                login(request, user)

                return redirect("home")

            else:

                return render(
                    request,
                    "auth_user/login.html",
                    {
                        "error": "You do not have permission to access the admin panel."
                    }
                )

        else:

            return render(
                request,
                "auth_user/login.html",
                {
                    "error": "Invalid username or password."
                }
            )

    return render(request, "auth_user/login.html")


@login_required
def admin_logout(request):
    if request.user.is_authenticated and request.user.is_staff:
        logout(request)

    return redirect('home')








def home(request):
    products = product.objects.all()
    clients = client.objects.all()
    
    context = {
        'products': products,
        'clients': clients
    }
    return render(request, 'Home/home.html', context)


def about(request):
    
    
    return render(request, 'Home/about.html')


def contact(request):
    return render(request, 'Home/contact.html')



def recognitions_page(request):
    recognition_list = recognition.objects.all()

    context = {
        'recognitions': recognition_list
    }

    return render(request, 'Home/recognition.html', context)


def clients(request):
    clients = client.objects.all()
    
    context = {
        'clients': clients
    }
    return render(request, 'Home/clients.html', context)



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




def activities_page(request):
    activities_list = activities.objects.all()

    context = {
        'activities': activities_list
    }

    return render(request, 'Home/activities.html', context)



def csr_page(request):
    
    return render(request, 'Home/csr.html')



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
    
    
    
    

def machines_page(request):
    machines_list = machines.objects.all()

    context = {
        'machines': machines_list
    }

    return render(request, 'Home/machines.html', context)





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

    return render(request, 'Compliance/environment.html', context)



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

    return render(request, 'Compliance/social.html', context)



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

    return render(request, 'Home/jobs.html', context)


def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    context = {
        'job': job
    }

    return render(request, 'Home/job_detail.html', context)



# =========================================================
# JOB APPLICATION
# =========================================================

def apply_job(request, job_id):

    job = get_object_or_404(Job, id=job_id)

    # Check whether this email has already applied
    # for this particular job
    if request.method == 'POST':

        email = request.POST.get('email', '').strip().lower()

        already_applied = JobApplication.objects.filter(
            job=job,
            email__iexact=email
        ).exists()

        if already_applied:

            messages.error( request, 'You have already applied for this job.')

            return redirect( 'job_detail', job_id=job.id)

        form = JobApplicationForm( request.POST, request.FILES)

        if form.is_valid():

            application = form.save(commit=False)

            # Connect application with the selected job
            application.job = job

            application.save()

            messages.success( request, 'Your application has been submitted successfully.')

            return redirect( 'job_detail', job_id=job.id)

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
@login_required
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

@login_required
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

@login_required
def admin_edit_job(request, job_id):

    job = get_object_or_404(Job, id=job_id)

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

@login_required
def admin_delete_job(request, job_id):

    job = get_object_or_404(Job, id=job_id)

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
@login_required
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

@login_required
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

@login_required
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
    
    
    
    
    
    
    
def glance_page(request):
    
    return render(request, "Home/glance.html")