from django.db import models

# Create your models here.
class product(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(upload_to='media/product_images/', null=True, blank=True)

    def __str__(self):
        return self.name
    
    

class client(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(upload_to='media/client_images/', null=True, blank=True)

    def __str__(self):
        return self.name
    
    

class recognition(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to='media/recognition_images/', null=True, blank=True)

    def __str__(self):
        return self.name
    

class jeans(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(upload_to='media/jeans_images/', null=True, blank=True)

    def __str__(self):
        return self.name
    
    
class shorts(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(upload_to='media/shorts_images/', null=True, blank=True)

    def __str__(self):
        return self.name
    

class kids(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(upload_to='media/kids_images/', null=True, blank=True)

    def __str__(self):
        return self.name
    
    

class activities(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to='media/activities_images/', null=True, blank=True)

    def __str__(self):
        return self.name
    
    

class machines(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    unit_number = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(upload_to='media/machine_images/', null=True, blank=True)

    def __str__(self):
        return self.name
    
    
    
    


class environment(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.name
    
class Ananta_Garments_Ltd_env_Model(models.Model):
    
    env_type = models.ForeignKey(environment, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=100, null=True, blank=True)
    pdf = models.FileField(upload_to='media/environment_pdf/Ananta_Garments_Ltd', null=True, blank=True)

    def __str__(self):
        return self.title






#========================================================================================================

class environment(models.Model):

    name = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name



class Ananta_Garments_Ltd_env_Model(models.Model):

    env_type = models.ForeignKey(
        environment,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    pdf = models.FileField(
        upload_to='media/environment_pdf/Ananta_Garments_Ltd/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title




class Ananta_Jeanwear_Ltd_env_Model(models.Model):

    env_type = models.ForeignKey(
        environment,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    pdf = models.FileField(
        upload_to='media/environment_pdf/Ananta_Jeanwear_Ltd/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title



class ABM_Fashion_Ltd_env_Model(models.Model):

    env_type = models.ForeignKey(
        environment,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    pdf = models.FileField(
        upload_to='media/environment_pdf/ABM_Fashion_Ltd/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title




class Paradise_Washing_Plant_Ltd_env_Model(models.Model):

    env_type = models.ForeignKey(
        environment,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    pdf = models.FileField(
        upload_to='media/environment_pdf/Paradise_Washing_Plant_Ltd/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title
    
    
    
    
    
    
    
    
    
    
    
class Social_Model(models.Model):

    name = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name



class Ananta_Garments_Ltd_Social_Model(models.Model):

    social_type = models.ForeignKey(
        Social_Model,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    pdf = models.FileField(
        upload_to='media/social_pdf/Ananta_Garments_Ltd/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title



class Ananta_Jeanwear_Ltd_Social_Model(models.Model):

    social_type = models.ForeignKey(
        Social_Model,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    pdf = models.FileField(
        upload_to='media/social_pdf/Ananta_Jeanwear_Ltd/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title



class ABM_Fashion_Ltd_Social_Model(models.Model):

    social_type = models.ForeignKey(
        Social_Model,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    pdf = models.FileField(
        upload_to='media/social_pdf/ABM_Fashion_Ltd/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title



class Paradise_Washing_Plant_Ltd_Social_Model(models.Model):

    social_type = models.ForeignKey(
        Social_Model,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    pdf = models.FileField(
        upload_to='media/social_pdf/Paradise_Washing_Plant_Ltd/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title