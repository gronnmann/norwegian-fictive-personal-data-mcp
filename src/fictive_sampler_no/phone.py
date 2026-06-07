import random


def random_fictive_phone() -> str:
    """Return a Norwegian phone number from Nkom's reserved TV/film range
    (6805 0000 – 6805 9999, BLOKKERT). 10 000 numbers, never used for real
    subscribers."""
    suffix = random.randint(0, 9999)
    return f"6805 {suffix:04d}"
