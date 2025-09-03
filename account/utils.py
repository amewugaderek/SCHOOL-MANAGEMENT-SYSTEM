# Helper functions (could be placed elsewhere in your code)
def validate_email_format(email):
    """Basic email format validation"""
    from django.core.validators import validate_email
    from django.core.exceptions import ValidationError
    try:
        validate_email(email)
        return True
    except ValidationError:
        return False


def parse_date(date_str):
    """Parse date string into date object"""
    from datetime import datetime
    try:
        return datetime.strptime(date_str, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        raise ValueError("Invalid date format. Expected YYYY-MM-DD")