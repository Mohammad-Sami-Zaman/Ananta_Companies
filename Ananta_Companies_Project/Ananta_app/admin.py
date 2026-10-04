from django.contrib import admin

# Register your models here.
from Ananta_app.models import *


admin.site.register([product, client, recognition, jeans, shorts, kids, activities])