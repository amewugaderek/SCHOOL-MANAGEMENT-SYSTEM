import django_filters
from .models.StudentFee import StudentFee

class StudentFeeFilter(django_filters.FilterSet):
    """Filter view for  student fees."""
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    grade_level = django_filters.CharFilter(field_name='grade_level__id', lookup_expr='iexact')
    paid_amount = django_filters.NumberFilter(field_name='')
    status = django_filters.NumberFilter(field_name='price', lookup_expr='gt')

    class Meta:
        model = StudentFee
        fields = ['grade_level', 'student']