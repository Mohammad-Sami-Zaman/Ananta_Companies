from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include

from Ananta_app.views import *


urlpatterns = [

    # =========================================================
    # PUBLIC WEBSITE
    # =========================================================

    path('', home, name='home'),

    path('about/', about, name='about'),

    path('contact/', contact, name='contact'),

    path(
        'recognition/',
        recognitions_page,
        name='recognition'
    ),

    path(
        'clients/',
        clients,
        name='clients'
    ),

    path(
        'jeans/',
        jeans_page,
        name='jeans'
    ),

    path(
        'shorts/',
        shorts_page,
        name='shorts'
    ),

    path(
        'kids/',
        kids_page,
        name='kids'
    ),

    path(
        'directors/',
        directors_page,
        name='directors'
    ),

    path(
        'activities/',
        activities_page,
        name='activities'
    ),

    path(
        'csr/',
        csr_page,
        name='csr'
    ),

    path(
        'machines/',
        machines_page,
        name='machines'
    ),

    path(
        'sub-business/',
        sub_bus_page,
        name='sub_business'
    ),


    # =========================================================
    # SUB BUSINESSES
    # =========================================================

    path(
        'ananta_garments/',
        ananta_garments,
        name='ananta_garments'
    ),

    path(
        'ananta_sportswear/',
        ananta_sportswear,
        name='ananta_sportswear'
    ),

    path(
        'ananta_jeanswear/',
        ananta_jeanswear,
        name='ananta_jeanswear'
    ),

    path(
        'abm_fashions/',
        abm_fashions,
        name='abm_fashions'
    ),

    path(
        'paradise_washing/',
        paradise_washing,
        name='paradise_washing'
    ),

    path(
        'ananta_overseas/',
        ananta_overseas,
        name='ananta_overseas'
    ),


    # =========================================================
    # COMPLIANCE
    # =========================================================

    path(
        'environment/',
        environment_page,
        name='environment'
    ),

    path(
        'social/',
        social_page,
        name='social'
    ),

    path(
        'safety/',
        safety_page,
        name='safety'
    ),


    # =========================================================
    # OTHER PUBLIC PAGES
    # =========================================================

    path(
        'glance/',
        glance_page,
        name='glance'
    ),

    path(
        'news/',
        news_page,
        name='news'
    ),


    # =========================================================
    # PUBLIC JOBS
    # =========================================================

    path(
        'jobs/',
        jobs,
        name='jobs'
    ),

    path(
        'jobs/<int:job_id>/',
        job_detail,
        name='job_detail'
    ),

    path(
        'jobs/<int:job_id>/apply/',
        apply_job,
        name='apply_job'
    ),


    # =========================================================
    # PRIVATE ADMIN URLS
    # =========================================================

    path(
        'control-ajan/any-decoy-routes/',
        include('Ananta_app.admin_urls')
    ),

]


# =========================================================
# MEDIA FILES
# =========================================================

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)


















































# from django.contrib import admin
# from django.conf import settings
# from django.conf.urls.static import static
# from django.urls import path

# from Ananta_app.views import *

# urlpatterns = [
#     path('admin_login/', admin_login, name='admin_login'),
#     path('admin_logout/', admin_logout, name='admin_logout'),
    
    
    
#     path('', home, name='home'),
#     path('about/', about, name='about'),
#     path('contact/', contact, name='contact'), 
#     path('recognition/', recognitions_page, name='recognition'),
#     path('clients/', clients, name='clients'),
#     path('jeans/', jeans_page, name='jeans'),
#     path('shorts/', shorts_page, name='shorts'),
#     path('kids/', kids_page, name='kids'),
#     path('directors/', directors_page, name='directors'),
#     path('activities/', activities_page, name='activities'),
#     path('csr/', csr_page, name='csr'),
#     path('machines/', machines_page, name='machines'),
    
#     path('sub-business/', sub_bus_page, name='sub_business'),
    
    
    
#     path('ananta_garments/', ananta_garments, name='ananta_garments'),
#     path('ananta_sportswear/', ananta_sportswear, name='ananta_sportswear'),
#     path('ananta_jeanswear/', ananta_jeanswear, name='ananta_jeanswear'),
#     path('abm_fashions/', abm_fashions, name='abm_fashions'),
#     path('paradise_washing/', paradise_washing, name='paradise_washing'),
#     path('ananta_overseas/', ananta_overseas, name='ananta_overseas'),
    
    
    
    
    
#     path('environment/', environment_page, name='environment'),
#     path('social/', social_page, name='social'),
#     path('safety/', safety_page, name='safety'),
    
#     path('glance/', glance_page, name = 'glance'),
#     path('news/', news_page, name = 'news'),

    
    
    
    
    
#     # =========================================================
#     # PUBLIC JOBS
#     # =========================================================

#     path(
#         'jobs/', jobs, name='jobs'),

#     path('jobs/<int:job_id>/', job_detail, name='job_detail'),

#     # =========================================================
#     # JOB APPLICATION
#     # =========================================================

#     path('jobs/<int:job_id>/apply/',apply_job,name='apply_job'),

#     # =========================================================
#     # CUSTOM ADMIN - JOB MANAGEMENT
#     # =========================================================

#     path('admin-panel/jobs/', admin_jobs, name='admin_jobs'),

#     path('admin-panel/jobs/add/',admin_add_job,name='admin_add_job'),

#     path('admin-panel/jobs/<int:job_id>/edit/',admin_edit_job,name='admin_edit_job'),

#     path('admin-panel/jobs/<int:job_id>/delete/', admin_delete_job, name='admin_delete_job'),

#     # =========================================================
#     # CUSTOM ADMIN - JOB APPLICATIONS
#     # =========================================================

#     path('admin-panel/applications/', admin_applications, name='admin_applications'),

#     path( 'admin-panel/applications/<int:application_id>/', admin_application_detail, name='admin_application_detail'),

#     path('admin-panel/applications/<int:application_id>/status/', admin_update_application_status, name='admin_update_application_status'),



#     # =========================================================
#     # CUSTOM ADMIN - NEWS MANAGEMENT
#     # =========================================================

#     path( 'admin-panel/news/',admin_news_list, name='admin_news_list'),

#     path( 'admin-panel/news/add/', admin_news_add, name='admin_news_add'),

#     path( 'admin-panel/news/<int:news_id>/edit/', admin_news_edit, name='admin_news_edit'),

#     path( 'admin-panel/news/<int:news_id>/delete/', admin_news_delete, name='admin_news_delete'),



#     # =========================================================
#     # PUBLIC RECOGNITION
#     # =========================================================

#     # =========================================================
#     # CUSTOM ADMIN - RECOGNITION
#     # =========================================================

#     path('admin-panel/recognition/', admin_recognition_list,  name='admin_recognition_list'),

#     path( 'admin-panel/recognition/add/', admin_recognition_add, name='admin_recognition_add'),

#     path('admin-panel/recognition/<int:recognition_id>/edit/',admin_recognition_edit,name='admin_recognition_edit'),

#     path( 'admin-panel/recognition/<int:recognition_id>/delete/', admin_recognition_delete, name='admin_recognition_delete'),


#     # =========================================================
#     # PUBLIC ACTIVITIES
#     # =========================================================

#     # =========================================================
#     # CUSTOM ADMIN - ACTIVITIES
#     # =========================================================

#     path( 'admin-panel/activities/', admin_activities_list, name='admin_activities_list'),

#     path( 'admin-panel/activities/add/', admin_activities_add, name='admin_activities_add'),

#     path( 'admin-panel/activities/<int:activity_id>/edit/',  admin_activities_edit, name='admin_activities_edit'),

#     path( 'admin-panel/activities/<int:activity_id>/delete/', admin_activities_delete, name='admin_activities_delete'),


# ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
