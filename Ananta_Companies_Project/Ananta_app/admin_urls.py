
from django.urls import path

from Ananta_app.views import (
    admin_login,
    admin_logout,
    admin_dashboard,

    # Jobs
    admin_jobs,
    admin_add_job,
    admin_edit_job,
    admin_delete_job,

    # Applications
    admin_applications,
    admin_application_detail,
    admin_application_cv,
    admin_update_application_status,
    admin_delete_application,

    # News
    admin_news_list,
    admin_news_add,
    admin_news_edit,
    admin_news_delete,

    # Recognition
    admin_recognition_list,
    admin_recognition_add,
    admin_recognition_edit,
    admin_recognition_delete,

    # Activities
    admin_activities_list,
    admin_activities_add,
    admin_activities_edit,
    admin_activities_delete,
)


urlpatterns = [

    # =========================================================
    # ADMIN LOGIN
    # =========================================================

    path(
        'admin_login/',
        admin_login,
        name='admin_login'
    ),

    # =========================================================
    # ADMIN DASHBOARD
    # =========================================================

    path(
        'dashboard/',
        admin_dashboard,
        name='admin_dashboard'
    ),

    # =========================================================
    # ADMIN LOGOUT
    # =========================================================

    path(
        'logout/',
        admin_logout,
        name='admin_logout'
    ),

    # =========================================================
    # ADMIN - JOB MANAGEMENT
    # =========================================================

    path(
        'jobs/',
        admin_jobs,
        name='admin_jobs'
    ),

    path(
        'jobs/add/',
        admin_add_job,
        name='admin_add_job'
    ),

    path(
        'jobs/<int:job_id>/edit/',
        admin_edit_job,
        name='admin_edit_job'
    ),

    path(
        'jobs/<int:job_id>/delete/',
        admin_delete_job,
        name='admin_delete_job'
    ),

    # =========================================================
    # ADMIN - JOB APPLICATIONS
    # =========================================================

    path(
        'applications/',
        admin_applications,
        name='admin_applications'
    ),

    path(
        'applications/<int:application_id>/',
        admin_application_detail,
        name='admin_application_detail'
    ),

    # Protected CV viewing and downloading
    path(
        'applications/<int:application_id>/cv/',
        admin_application_cv,
        name='admin_application_cv'
    ),

    path(
        'applications/<int:application_id>/status/',
        admin_update_application_status,
        name='admin_update_application_status'
    ),

    path(
        'applications/<int:application_id>/delete/',
        admin_delete_application,
        name='admin_delete_application'
    ),

    # =========================================================
    # ADMIN - NEWS MANAGEMENT
    # =========================================================

    path(
        'news/',
        admin_news_list,
        name='admin_news_list'
    ),

    path(
        'news/add/',
        admin_news_add,
        name='admin_news_add'
    ),

    path(
        'news/<int:news_id>/edit/',
        admin_news_edit,
        name='admin_news_edit'
    ),

    path(
        'news/<int:news_id>/delete/',
        admin_news_delete,
        name='admin_news_delete'
    ),

    # =========================================================
    # ADMIN - RECOGNITION
    # =========================================================

    path(
        'recognition/',
        admin_recognition_list,
        name='admin_recognition_list'
    ),

    path(
        'recognition/add/',
        admin_recognition_add,
        name='admin_recognition_add'
    ),

    path(
        'recognition/<int:recognition_id>/edit/',
        admin_recognition_edit,
        name='admin_recognition_edit'
    ),

    path(
        'recognition/<int:recognition_id>/delete/',
        admin_recognition_delete,
        name='admin_recognition_delete'
    ),

    # =========================================================
    # ADMIN - ACTIVITIES
    # =========================================================

    path(
        'activities/',
        admin_activities_list,
        name='admin_activities_list'
    ),

    path(
        'activities/add/',
        admin_activities_add,
        name='admin_activities_add'
    ),

    path(
        'activities/<int:activity_id>/edit/',
        admin_activities_edit,
        name='admin_activities_edit'
    ),

    path(
        'activities/<int:activity_id>/delete/',
        admin_activities_delete,
        name='admin_activities_delete'
    ),

]
