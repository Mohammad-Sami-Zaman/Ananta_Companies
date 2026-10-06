
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('Ananta_app.urls')),
    
    
    # path(
    #     'company-control-x7k9p/',
    #     include('Ananta_app.admin_urls')
    # ),
]
