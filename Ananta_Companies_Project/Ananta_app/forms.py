from django import forms
from Ananta_app.models import *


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
        
        
        
class NewsForm(forms.ModelForm):

    class Meta:
        model = News

        fields = [
            'title',
            'image',
            'describtion'
        ]

        widgets = {

            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter news title'
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),

            'describtion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write the news description...',
                'rows': 8
            }),
        }
        
        
        
        
        
        
        
        
# =========================================================
# RECOGNITION FORM
# =========================================================

class RecognitionForm(forms.ModelForm):

    class Meta:

        model = recognition

        fields = [
            'name',
            'description',
            'image'
        ]

        widgets = {

            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter recognition or award name'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write the recognition description...',
                'rows': 8
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
        }
        
        
        
        
        
        
        
    
# =========================================================
# ACTIVITIES FORM
# =========================================================

class ActivityForm(forms.ModelForm):

    class Meta:

        model = activities

        fields = [
            'name',
            'description',
            'image'
        ]

        widgets = {

            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter activity name'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write the activity description...',
                'rows': 8
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
        }