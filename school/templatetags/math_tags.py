from django import template

register = template.Library()

@register.filter
def sum_list(value):
    """Sum all values in a list."""
    try:
        return sum(value)
    except (TypeError, ValueError):
        return 0

@register.filter
def average(value):
    """Calculate average of a list."""
    try:
        if len(value) == 0:
            return 0
        return sum(value) / len(value)
    except (TypeError, ValueError, ZeroDivisionError):
        return 0

@register.filter
def percentage(value, total):
    """Calculate percentage."""
    try:
        if total == 0:
            return 0
        return round((value / total) * 100, 1)
    except (TypeError, ValueError, ZeroDivisionError):
        return 0