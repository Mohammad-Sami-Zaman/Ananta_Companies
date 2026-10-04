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
    
    
    