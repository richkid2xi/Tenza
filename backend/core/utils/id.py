from django.utils import timezone

current_date = timezone.now().date()


def generate_staff_id(username: str, dept: str):
    """
    Generate staff Id Depending on username, department and date
    """
    if not dept:
        dept = "EM"

    prefix = "PHI"
    post_fix = str(current_date.year % 100)
    middle_fix = username[:4]
    middle_fix_2 = username[-2:]

    staff_id = f"{prefix}-{post_fix}-{middle_fix}{middle_fix_2}-{dept}"

    return staff_id.upper()
