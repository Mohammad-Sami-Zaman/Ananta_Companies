from django import forms
from .models import Job, JobApplication


class JobForm(forms.ModelForm):

    class Meta:
        model = Job
        fields = [
            'title',
            'department',
            'location',
            'employment_type',
            'vacancy',
            'salary',
            'description',
            'requirements',
            'deadline',
        ]


class JobApplicationForm(forms.ModelForm):

    class Meta:
        model = JobApplication
        fields = [
            'name',
            'email',
            'phone',
            'address',
            'cover_letter',
            'cv',
        ]