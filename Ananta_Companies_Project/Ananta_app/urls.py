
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
]  + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
