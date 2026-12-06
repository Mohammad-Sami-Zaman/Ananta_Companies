
import re
import unicodedata
import zipfile
import olefile

from django import forms
from Ananta_app.models import *


# =========================================================
# UNICODE VALIDATION HELPERS
# =========================================================

def is_unicode_text_character(character):
    """
    Allows Unicode letters, combining marks, numbers,
    spaces and punctuation.

    Supports Bengali, English, Arabic and other scripts.
    """

    category = unicodedata.category(character)

    return category.startswith(('L', 'M', 'N', 'Z', 'P'))


def contains_unicode_letter(value):
    """
    Checks whether text contains at least one Unicode letter.
    """

    return any(
        unicodedata.category(character).startswith('L')
        for character in value
    )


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
                'maxlength': '150',
            }),

            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter your email address',
                'autocomplete': 'email',
            }),

            'phone': forms.TextInput(attrs={
                'placeholder': '01XXXXXXXXX or +8801XXXXXXXXX',
                'inputmode': 'tel',
                'title': (
                    'Enter 01XXXXXXXXX (11 digits) or '
                    '+8801XXXXXXXXX (14 characters).'
                ),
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

            'cv': forms.ClearableFileInput(attrs={
                'accept': '.pdf,.doc,.docx',
            }),
        }

    # -----------------------------------------------------
    # FULL NAME VALIDATION
    #
    # Supports Unicode letters, combining marks and
    # Unicode punctuation.
    #
    # Rejects:
    # 1. Names without letters.
    # 2. Repeated single characters.
    # 3. Repeated short character patterns.
    # 4. Excessively repeated words.
    # 5. Long ascending/descending English sequences.
    # 6. Unusually long English consonant sequences.
    # 7. Names exceeding 150 characters.
    # -----------------------------------------------------

    def clean_name(self):

        name = self.cleaned_data.get('name', '').strip()

        # -----------------------------------------------
        # BASIC VALIDATION
        # -----------------------------------------------

        if not name:
            raise forms.ValidationError(
                'Full name is required.'
            )

        if len(name) < 2:
            raise forms.ValidationError(
                'Full name must contain at least 2 characters.'
            )

        if len(name) > 150:
            raise forms.ValidationError(
                'Full name cannot exceed 150 characters.'
            )

        # -----------------------------------------------
        # UNICODE CHARACTER VALIDATION
        # -----------------------------------------------

        has_letter = False

        for character in name:

            category = unicodedata.category(character)

            if category.startswith('L'):
                has_letter = True

            elif category.startswith(('M', 'P', 'Z')):
                continue

            else:
                raise forms.ValidationError(
                    'Enter a valid name using letters, spaces '
                    'and punctuation only.'
                )

        if not has_letter:
            raise forms.ValidationError(
                'Full name must contain at least one letter.'
            )

        # -----------------------------------------------
        # NORMALIZE NAME FOR ANTI-SPAM VALIDATION
        #
        # Keep Unicode letters and combining marks.
        # Ignore spaces and punctuation so that inserting
        # separators does not bypass repeated-pattern checks.
        # -----------------------------------------------

        normalized_name = ''.join(
            character.casefold()
            for character in name
            if (
                unicodedata.category(character).startswith('L')
                or unicodedata.category(character).startswith('M')
            )
        )

        # -----------------------------------------------
        # REJECT LONG ASCENDING OR DESCENDING
        # ENGLISH ALPHABET SEQUENCES
        #
        # Examples:
        # ABCDEFGH
        # JKLMNOPQRST
        # ZYXWVUTS
        #
        # Rejects 8 or more consecutive letters moving
        # forward or backward through the English alphabet.
        # -----------------------------------------------

        sequence_length = 1

        for index in range(1, len(normalized_name)):

            previous_character = normalized_name[index - 1]
            current_character = normalized_name[index]

            if (
                previous_character.isascii()
                and current_character.isascii()
                and previous_character.isalpha()
                and current_character.isalpha()
            ):

                difference = (
                    ord(current_character)
                    - ord(previous_character)
                )

                if difference in (1, -1):
                    sequence_length += 1

                else:
                    sequence_length = 1

                if sequence_length >= 8:
                    raise forms.ValidationError(
                        'Please enter a realistic name. '
                        'Long alphabetical sequences are not allowed.'
                    )

            else:
                sequence_length = 1

        # -----------------------------------------------
        # REJECT UNUSUALLY LONG ENGLISH CONSONANT SEQUENCES
        #
        # Examples:
        # bcdfghjkl
        # qwrtypsdfgh
        #
        # Checks 8 or more consecutive English consonants.
        #
        # Spaces and punctuation have already been removed
        # from normalized_name, so inserting separators
        # cannot bypass this check.
        #
        # This check applies only to English alphabetic
        # characters. Other scripts are not affected.
        # -----------------------------------------------

        consonant_run = 0

        english_vowels = 'aeiouy'

        for character in normalized_name:

            if character.isascii() and character.isalpha():

                if character not in english_vowels:
                    consonant_run += 1

                else:
                    consonant_run = 0

                if consonant_run >= 8:
                    raise forms.ValidationError(
                        'Please enter a realistic name. '
                        'Unusually long consonant sequences '
                        'are not allowed.'
                    )

            else:
                consonant_run = 0

        # -----------------------------------------------
        # REJECT REPEATED SINGLE CHARACTERS
        #
        # Examples:
        # aaaaaaaaaaaaa
        # bbbbbbbbbbbbb
        # xxxxxxxxxxxxx
        # -----------------------------------------------

        if (
            len(normalized_name) >= 3
            and len(set(normalized_name)) == 1
        ):

            raise forms.ValidationError(
                'Please enter a valid name instead of '
                'repeating the same character.'
            )

        # -----------------------------------------------
        # REJECT REPEATED SHORT CHARACTER PATTERNS
        #
        # Examples:
        # AbAbAbAbAbAbAbAb
        # abcabcabcabcabcabc
        # xyzxyzxyzxyzxyzxyz
        # SamiSamiSamiSamiSamiSami
        #
        # Checks patterns of 1–4 characters repeated
        # at least 6 times.
        # -----------------------------------------------

        for pattern_length in range(
            1,
            min(5, len(normalized_name) // 6 + 1)
        ):

            if len(normalized_name) % pattern_length != 0:
                continue

            repetitions = (
                len(normalized_name) // pattern_length
            )

            if repetitions < 6:
                continue

            pattern = normalized_name[:pattern_length]

            if normalized_name == pattern * repetitions:

                raise forms.ValidationError(
                    'Please enter a realistic name instead of '
                    'repeating a character pattern.'
                )

        # -----------------------------------------------
        # REJECT EXCESSIVELY REPEATED WORDS
        #
        # Examples:
        # Sami Sami Sami
        # Mohammad Mohammad Mohammad
        # John John John John
        # -----------------------------------------------

        words = name.split()

        normalized_words = [
            word.casefold()
            for word in words
        ]

        if (
            len(normalized_words) >= 3
            and len(set(normalized_words)) == 1
        ):

            raise forms.ValidationError(
                'Please enter your actual name instead '
                'of repeating the same word.'
            )

        # -----------------------------------------------
        # COUNT WORD REPETITIONS
        #
        # Reject a word repeated four or more times.
        # -----------------------------------------------

        word_counts = {}

        for word in normalized_words:

            word_counts[word] = (
                word_counts.get(word, 0) + 1
            )

        if any(
            count >= 4
            for count in word_counts.values()
        ):

            raise forms.ValidationError(
                'Please avoid repeating the same name '
                'multiple times.'
            )

        return name

    # -----------------------------------------------------
    # EMAIL VALIDATION
    # -----------------------------------------------------

    def clean_email(self):

        email = self.cleaned_data.get(
            'email',
            ''
        ).strip().lower()

        if not email:
            raise forms.ValidationError(
                'Email address is required.'
            )

        return email

    # -----------------------------------------------------
    # PHONE VALIDATION
    #
    # ACCEPTS ONLY TWO BANGLADESH PHONE FORMATS
    #
    # 1. Local:         01XXXXXXXXX (11 digits)
    # 2. International: +8801XXXXXXXXX (14 characters)
    # -----------------------------------------------------

    def clean_phone(self):

        phone = self.cleaned_data.get(
            'phone',
            ''
        ).strip()

        if not phone:
            raise forms.ValidationError(
                'Phone number is required.'
            )

        # Local Bangladesh format: 01XXXXXXXXX
        if re.fullmatch(r'01[0-9]{9}', phone):
            return phone

        # International Bangladesh format: +8801XXXXXXXXX
        if re.fullmatch(r'\+8801[0-9]{9}', phone):
            return phone

        raise forms.ValidationError(
            'Enter a valid Bangladesh phone number using either '
            '01XXXXXXXXX (11 digits) or +8801XXXXXXXXX (14 characters).'
        )

    # -----------------------------------------------------
    # ADDRESS VALIDATION
    #
    # Supports Unicode letters, marks, numbers, spaces
    # and punctuation from supported scripts.
    # -----------------------------------------------------

    def clean_address(self):

        address = self.cleaned_data.get('address') or ''
        address = address.strip()

        if not address:
            return address

        for character in address:

            if not is_unicode_text_character(character):
                raise forms.ValidationError(
                    'Address contains unsupported characters. '
                    'Use letters, numbers, spaces and punctuation only.'
                )

        if not contains_unicode_letter(address):
            raise forms.ValidationError(
                'Address must contain letters.'
            )

        return address

    # -----------------------------------------------------
    # COVER LETTER VALIDATION
    #
    # Supports Unicode letters, marks, numbers, spaces,
    # punctuation and the plus (+) symbol.
    # -----------------------------------------------------

    def clean_cover_letter(self):

        cover_letter = (
            self.cleaned_data.get('cover_letter') or ''
        )

        cover_letter = cover_letter.strip()

        if not cover_letter:
            return cover_letter

        for character in cover_letter:

            if (
                not is_unicode_text_character(character)
                and character != '+'
            ):

                raise forms.ValidationError(
                    'Cover letter contains unsupported characters. '
                    'Use normal text, numbers and standard punctuation.'
                )

        if not contains_unicode_letter(cover_letter):
            raise forms.ValidationError(
                'Cover letter must contain readable text.'
            )

        return cover_letter

    # -----------------------------------------------------
    # CV FILE VALIDATION
    #
    # Genuine PDF, DOC and DOCX files only.
    # Maximum file size: 5 MB.
    # -----------------------------------------------------

    def clean_cv(self):

        cv = self.cleaned_data.get('cv')

        if not cv:
            raise forms.ValidationError(
                'Please upload your CV.'
            )

        MAX_FILE_SIZE = 5 * 1024 * 1024

        if cv.size > MAX_FILE_SIZE:
            raise forms.ValidationError(
                'CV file size must not exceed 5 MB.'
            )

        filename = cv.name.lower()

        # -------------------------------------------------
        # PDF VALIDATION
        # -------------------------------------------------

        if filename.endswith('.pdf'):

            file_header = cv.read(5)
            cv.seek(0)

            if file_header != b'%PDF-':
                raise forms.ValidationError(
                    'Invalid PDF file. Please upload a genuine PDF.'
                )

        # -------------------------------------------------
        # DOCX VALIDATION
        # -------------------------------------------------

        elif filename.endswith('.docx'):

            try:

                with zipfile.ZipFile(cv) as archive:

                    file_list = archive.infolist()

                    if len(file_list) > 1000:
                        raise forms.ValidationError(
                            'Invalid Word document.'
                        )

                    total_uncompressed_size = sum(
                        item.file_size
                        for item in file_list
                    )

                    if total_uncompressed_size > 20 * 1024 * 1024:
                        raise forms.ValidationError(
                            'Word document contains too much data.'
                        )

                    required_files = {
                        '[Content_Types].xml',
                        'word/document.xml'
                    }

                    archive_files = set(
                        archive.namelist()
                    )

                    if not required_files.issubset(archive_files):
                        raise forms.ValidationError(
                            'Invalid DOCX file. '
                            'Upload a genuine Word document.'
                        )

                    if archive.testzip() is not None:
                        raise forms.ValidationError(
                            'The Word document is corrupted.'
                        )

            except zipfile.BadZipFile:

                raise forms.ValidationError(
                    'Invalid DOCX file.'
                )

            finally:
                cv.seek(0)

        # -------------------------------------------------
        # DOC VALIDATION
        # -------------------------------------------------

        elif filename.endswith('.doc'):

            try:

                if not olefile.isOleFile(cv):
                    raise forms.ValidationError(
                        'Invalid DOC file.'
                    )

                with olefile.OleFileIO(cv) as document:

                    if not document.exists('WordDocument'):
                        raise forms.ValidationError(
                            'Invalid Word DOC document.'
                        )

            except (OSError, IOError):

                raise forms.ValidationError(
                    'Invalid or corrupted DOC file.'
                )

            finally:
                cv.seek(0)

        # -------------------------------------------------
        # REJECT ALL OTHER FILE EXTENSIONS
        # -------------------------------------------------

        else:

            raise forms.ValidationError(
                'Only PDF, DOC and DOCX files are accepted.'
            )

        return cv


# =========================================================
# NEWS FORM
# =========================================================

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

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write the recognition description...',
                'rows': 8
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
