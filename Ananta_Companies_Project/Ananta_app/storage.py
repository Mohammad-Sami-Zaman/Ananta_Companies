
from django.conf import settings
from django.core.files.storage import FileSystemStorage


class PrivateCVStorage(FileSystemStorage):
    """
    Stores applicant CV files outside the public MEDIA_ROOT.

    CVs must be accessed through an authorized Django view,
    not through a direct public URL.
    """

    def __init__(self, *args, **kwargs):
        kwargs["location"] = (
            settings.BASE_DIR / "private_media"
        )

        super().__init__(*args, **kwargs)

    def url(self, name):
        """
        Prevent Django templates or other code from generating
        a public URL for a private CV.
        """
        raise ValueError(
            "Private CV files do not have public URLs. "
            "Use the protected CV view."
        )


private_cv_storage = PrivateCVStorage()
