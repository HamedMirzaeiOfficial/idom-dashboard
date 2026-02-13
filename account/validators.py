from re import match
from django.core.exceptions import ValidationError


def international_phone_validator(value):
    """Validate E.164 international format e.g. +14155552671.
    Allows optional leading '+' and 8-15 digits starting with 1-9.
    """
    if not bool(match(pattern=r"^\+?[1-9]\d{7,14}$", string=value)):
        raise ValidationError(message="Invalid phone number.")

# Backward-compatible alias
def phone_number_validator(value):
    return international_phone_validator(value)

def avatar_validator(value):
    if value.size > 2097152:
        raise ValidationError("Image size must be less than 2MB.")