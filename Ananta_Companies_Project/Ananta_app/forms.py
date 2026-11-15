import re
import unicodedata

from django import forms
from Ananta_app.models import *


# =========================================================
# JOB FORM
# =========================================================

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


# =========================================================
# JOB APPLICATION FORM
# =========================================================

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

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Enter your full name',
                'autocomplete': 'name',
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter your email address',
                'autocomplete': 'email',
            }),

            'phone': forms.TextInput(attrs={
                'placeholder': 'Enter digits only',
                'inputmode': 'numeric',
                'pattern': '[0-9]+',
                'title': 'Enter digits only. Do not use spaces or special characters.',
                'autocomplete': 'tel',
            }),

            'address': forms.Textarea(attrs={
                'placeholder': 'Enter your address',
                'rows': 3,
            }),

            'cover_letter': forms.Textarea(attrs={
                'placeholder': 'Write your cover letter...',
                'rows': 6,
            }),
        }

    # -----------------------------------------------------
    # FULL NAME VALIDATION
    # Allows letters, spaces, hyphens, apostrophes and dots.
    # -----------------------------------------------------

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()

        if not name:
            raise forms.ValidationError('Full name is required.')

        name_pattern = r"[^\W\d_]+(?:[ '\u2019.-][^\W\d_]+)*"

        if not re.fullmatch(name_pattern, name, flags=re.UNICODE):
            raise forms.ValidationError(
                'Enter a valid name using letters, spaces, hyphens, apostrophes or dots only.'
            )

        if len(name) < 2:
            raise forms.ValidationError(
                'Full name must contain at least 2 characters.'
            )

        return name

    # -----------------------------------------------------
    # EMAIL VALIDATION
    # Django's EmailField already checks email format.
    # -----------------------------------------------------

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()

        if not email:
            raise forms.ValidationError('Email address is required.')

        return email

    # -----------------------------------------------------
    # PHONE VALIDATION
    # Allows digits only.
    # Example: 01712345678
    # -----------------------------------------------------

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()

        if not phone:
            raise forms.ValidationError('Phone number is required.')

        if not re.fullmatch(r'[0-9]+', phone):
            raise forms.ValidationError(
                'Phone number must contain digits only. Spaces and special characters are not allowed.'
            )

        if len(phone) < 7 or len(phone) > 15:
            raise forms.ValidationError(
                'Enter a phone number containing 7 to 15 digits.'
            )

        return phone

    # -----------------------------------------------------
    # ADDRESS VALIDATION
    # Allows letters, numbers, spaces and common address
    # punctuation.
    # -----------------------------------------------------

    def clean_address(self):
        address = self.cleaned_data.get('address') or ''
        address = address.strip()

        if not address:
            return address

        allowed_punctuation = ".,#/'()-"

        for character in address:
            category = unicodedata.category(character)

            if (
                not category.startswith(('L', 'M', 'N', 'Z'))
                and character not in allowed_punctuation
            ):
                raise forms.ValidationError(
                    'Address contains unsupported characters. Use letters, numbers, spaces and normal address punctuation only.'
                )

        if not any(unicodedata.category(c).startswith('L') for c in address):
            raise forms.ValidationError(
                'Address must contain letters.'
            )

        return address

    # -----------------------------------------------------
    # COVER LETTER VALIDATION
    # Allows normal writing and standard punctuation.
    # Rejects emojis and unsupported symbols.
    # -----------------------------------------------------

    def clean_cover_letter(self):
        cover_letter = self.cleaned_data.get('cover_letter') or ''
        cover_letter = cover_letter.strip()

        if not cover_letter:
            return cover_letter

        allowed_punctuation = ".,!?;:'\"()-/#&@+"

        for character in cover_letter:
            category = unicodedata.category(character)

            if (
                not category.startswith(('L', 'M', 'N', 'Z'))
                and character not in allowed_punctuation
            ):
                raise forms.ValidationError(
                    'Cover letter contains unsupported characters. Use normal text, numbers and standard punctuation.'
                )

        if not any(unicodedata.category(c).startswith('L') for c in cover_letter):
            raise forms.ValidationError(
                'Cover letter must contain readable text.'
            )

        return cover_letter
        
        
        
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