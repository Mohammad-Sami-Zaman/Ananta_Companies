from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

from Ananta_app.views import *

urlpatterns = [
    # =========================================================
    # PUBLIC JOBS
    # =========================================================

    path(
        'jobs/', jobs, name='jobs'
    ),

    path(
        'jobs/<int:job_id>/', job_detail, name='job_detail'
    ),

    # =========================================================
    # JOB APPLICATION
    # =========================================================

    path(
        'jobs/<int:job_id>/apply/',apply_job,name='apply_job'
    ),

    # =========================================================
# CUSTOM ADMIN - JOB MANAGEMENT
# =========================================================

path(
    'admin-panel/jobs/',
    admin_jobs,
    name='admin_jobs'
),

path(
    'admin-panel/jobs/add/',
    admin_add_job,
    name='admin_add_job'
),

path(
    'admin-panel/jobs/<int:job_id>/edit/',
    admin_edit_job,
    name='admin_edit_job'
),

path(
    'admin-panel/jobs/<int:job_id>/delete/',
    admin_delete_job,
    name='admin_delete_job'
),

# =========================================================
# CUSTOM ADMIN - JOB APPLICATIONS
# =========================================================

path(
    'admin-panel/applications/',
    admin_applications,
    name='admin_applications'
),

path(
    'admin-panel/applications/<int:application_id>/',
    admin_application_detail,
    name='admin_application_detail'
),

path(
    'admin-panel/applications/<int:application_id>/status/',
    admin_update_application_status,
    name='admin_update_application_status'
),







# =========================================================
# CUSTOM ADMIN - NEWS MANAGEMENT
# =========================================================

path(
    'admin-panel/news/',
    admin_news_list,
    name='admin_news_list'
),

path(
    'admin-panel/news/add/',
    admin_news_add,
    name='admin_news_add'
),

path(
    'admin-panel/news/<int:news_id>/edit/',
    admin_news_edit,
    name='admin_news_edit'
),

path(
    'admin-panel/news/<int:news_id>/delete/',
    admin_news_delete,
    name='admin_news_delete'
),












# =========================================================
# PUBLIC RECOGNITION
# =========================================================

# =========================================================
# CUSTOM ADMIN - RECOGNITION
# =========================================================

path(
    'admin-panel/recognition/',
    admin_recognition_list,
    name='admin_recognition_list'
),

path(
    'admin-panel/recognition/add/',
    admin_recognition_add,
    name='admin_recognition_add'
),

path(
    'admin-panel/recognition/<int:recognition_id>/edit/',
    admin_recognition_edit,
    name='admin_recognition_edit'
),

path(
    'admin-panel/recognition/<int:recognition_id>/delete/',
    admin_recognition_delete,
    name='admin_recognition_delete'
),










# =========================================================
# PUBLIC ACTIVITIES
# =========================================================

# =========================================================
# CUSTOM ADMIN - ACTIVITIES
# =========================================================

path(
    'admin-panel/activities/',
    admin_activities_list,
    name='admin_activities_list'
),

path(
    'admin-panel/activities/add/',
    admin_activities_add,
    name='admin_activities_add'
),

path(
    'admin-panel/activities/<int:activity_id>/edit/',
    admin_activities_edit,
    name='admin_activities_edit'
),

path(
    'admin-panel/activities/<int:activity_id>/delete/',
    admin_activities_delete,
    name='admin_activities_delete'
),


] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
