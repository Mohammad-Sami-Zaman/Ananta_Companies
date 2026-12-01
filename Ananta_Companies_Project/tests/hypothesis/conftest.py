
from hypothesis import settings

# =========================================================
# HYPOTHESIS CONFIGURATION
# =========================================================

settings.register_profile(
    "ananta",
    max_examples=100,
    deadline=None,
    print_blob=True,
)

settings.load_profile("ananta")
