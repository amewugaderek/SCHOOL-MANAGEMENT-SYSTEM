import django_filters
from records.models.attendance import AttendanceRecord
from django.db.models import Q


class AttendanceRecordsFilter(django_filters.FilterSet):
    """filter class for Attendance Records"""
        # Room filters
    class_name = django_filters.CharFilter(
        field_name='room__room_name', 
        lookup_expr='icontains',
        label='Room Name Contains'
    )
    
    academic_year = django_filters.CharFilter(
        field_name='academic_year__year',
        lookup_expr='icontains',
        label='Academic Year Contains'
    )
    academic_term = django_filters.CharFilter(
        field_name='academic_term__term',
        lookup_expr='icontains',
        label='Academic Term Contains'
    )

    class Meta:
        model = AttendanceRecord
        fields = ['class_name', 'academic_year', 'academic_term', 'date']

    