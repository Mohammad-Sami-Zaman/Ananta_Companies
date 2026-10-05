
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

from Ananta_app.views import *

urlpatterns = [
    path('', home, name='home'),
    path('about/', about, name='about'),
    path('contact/', contact, name='contact'), 
    path('recognition/', recognitions_page, name='recognition'),
    path('clients/', clients, name='clients'),
    path('jeans/', jeans_page, name='jeans'),
    path('shorts/', shorts_page, name='shorts'),
    path('kids/', kids_page, name='kids'),
    path('directors/', directors_page, name='directors'),
    path('activities/', activities_page, name='activities'),
    path('csr/', csr_page, name='csr'),
    path('machines/', machines_page, name='machines'),
    
    path('sub-business/', sub_bus_page, name='sub_business'),
    
    
    
    path('ananta_garments/', ananta_garments, name='ananta_garments'),
    path('ananta_sportswear/', ananta_sportswear, name='ananta_sportswear'),
    path('ananta_jeanswear/', ananta_jeanswear, name='ananta_jeanswear'),
    path('abm_fashions/', abm_fashions, name='abm_fashions'),
    path('paradise_washing/', paradise_washing, name='paradise_washing'),
    path('ananta_overseas/', ananta_overseas, name='ananta_overseas'),
    
    
    
    
    
    path('environment/', environment_page, name='environment'),
    path('social/', social_page, name='social'),
    path('safety/', safety_page, name='safety'),
]  + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
