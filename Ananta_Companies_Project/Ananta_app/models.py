
from django.db import models
from django.db.models.functions import Lower

from .storage import private_cv_storage


# ============================================================
# PRODUCT
# ============================================================

class product(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(
        upload_to='media/product_images/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# ============================================================
# CLIENT
# ============================================================

class client(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(
        upload_to='media/client_images/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# ============================================================
# RECOGNITION
# ============================================================

class recognition(models.Model):
    name = models.CharField(max_length=300, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image = models.ImageField(
        upload_to='media/recognition_images/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# ============================================================
# JEANS
# ============================================================

class jeans(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(
        upload_to='media/jeans_images/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# ============================================================
# SHORTS
# ============================================================

class shorts(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(
        upload_to='media/shorts_images/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# ============================================================
# KIDS
# ============================================================

class kids(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(
        upload_to='media/kids_images/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# ============================================================
# ACTIVITIES
# ============================================================

class activities(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image = models.ImageField(
        upload_to='media/activities_images/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# ============================================================
# MACHINES
# ============================================================

class machines(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    unit_number = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(
        upload_to='media/machine_images/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


# ============================================================
# ENVIRONMENT
# ============================================================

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


# ============================================================
# SOCIAL
# ============================================================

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


# ============================================================
# JOB
# ============================================================

class Job(models.Model):

    EMPLOYMENT_TYPES = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
    ]

    title = models.CharField(max_length=200)

    department = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )

    location = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )

    employment_type = models.CharField(
        max_length=30,
        choices=EMPLOYMENT_TYPES,
        default='full_time'
    )

    vacancy = models.PositiveIntegerField(default=1)

    salary = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )

    description = models.TextField()

    requirements = models.TextField()

    deadline = models.DateField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


# ============================================================
# JOB APPLICATION
# ============================================================

class JobApplication(models.Model):

    STATUS_CHOICES = [
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('waiting', 'Waiting'),
    ]

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applications'
    )

    name = models.CharField(max_length=150)

    email = models.EmailField()

    phone = models.CharField(max_length=30)

    address = models.TextField(
        blank=True,
        null=True
    )

    cover_letter = models.TextField(
        blank=True,
        null=True
    )

    # PRIVATE CV STORAGE
    cv = models.FileField(
        upload_to='job_applications/cv/',
        storage=private_cv_storage
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='waiting'
    )

    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.job.title}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                "job",
                name="unique_application_per_job_email",
            )
        ]


# ============================================================
# NEWS
# ============================================================

class News(models.Model):

    title = models.CharField(max_length=200, null=True, blank=True)
    image = models.ImageField(upload_to='media/news', null=True, blank=True)
    describtion = models.TextField(null=True, blank=True )

    def __str__(self):
        return self.title
