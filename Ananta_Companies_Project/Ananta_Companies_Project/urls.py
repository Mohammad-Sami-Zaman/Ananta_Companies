
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    path('', include('Ananta_app.urls')),
    
    
    path('control-ajan/any-routes/', include('Ananta_app.admin_urls')),
]
