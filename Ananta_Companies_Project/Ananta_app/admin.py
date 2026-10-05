from django.contrib import admin

# Register your models here.
from Ananta_app.models import *


admin.site.register([product, client, recognition, jeans, shorts, kids, activities, machines])


admin.site.register([environment, Ananta_Garments_Ltd_env_Model, Ananta_Jeanwear_Ltd_env_Model, ABM_Fashion_Ltd_env_Model, Paradise_Washing_Plant_Ltd_env_Model])