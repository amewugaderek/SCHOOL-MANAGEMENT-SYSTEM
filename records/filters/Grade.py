import django_filters
from django.db.models import Q

from school.models import AcademicTerm
from school.models import AcademicYear
from records.models.studentGrade import StudentGrade

class GradeFilter(django_filters.FilterSet):
    # Custom full name filter that searches both first and last names
    student_full_name = django_filters.CharFilter(
        method='filter_by_student_full_name',
        label='Student Name'
    )
    
    grade_type_name = django_filters.CharFilter(
        field_name='grade_type__name',
        lookup_expr='icontains',
        label='Grade Type'
    )
    
    score = django_filters.NumberFilter()
    score__gt = django_filters.NumberFilter(
        field_name='score', 
        lookup_expr='gt', 
        label='Score >'
        
    )
    score__lt = django_filters.NumberFilter(
        field_name='score', 
        lookup_expr='lt', 
        label='Score <'
    )
    
    academic_term = django_filters.ModelChoiceFilter(
        field_name='academic_term',
        queryset=lambda request: AcademicTerm.objects.filter(is_active=True),
        label='Term'
    )
    
    academic_year = django_filters.ModelChoiceFilter(
        field_name='academic_year',
        queryset=lambda request: AcademicYear.objects.filter(is_active=True),
        label='Academic Year'
    )
    
    created_at = django_filters.DateFromToRangeFilter(
        field_name='created_at',
        label='Date Range'
    )

    class Meta:
        model = StudentGrade
        fields = [
            'grade_class_subject',
            'student',
            'academic_term',
            'academic_year'
        ]

    def filter_by_student_full_name(self, queryset, name, value):
        """
        Custom filter method to search by student's full name (first + last name)
        """
        return queryset.filter(
            Q(student__first_name__icontains=value) |
            Q(student__last_name__icontains=value) |
            Q(student__first_name__istartswith=value) |
            Q(student__last_name__istartswith=value)
        )
    



class GradeHistoryFilter(django_filters.FilterSet):
    # Custom full name filter that searches both first and last names
    student_full_name = django_filters.CharFilter(
        method='filter_by_student_full_name',
        label='Student Name'
    )
    
    grade_type_name = django_filters.CharFilter(
        field_name='grade_type__name',
        lookup_expr='icontains',
        label='Grade Type'
    )
    
    score__lt = django_filters.NumberFilter(
        field_name='score', 
        lookup_expr='lt', 
        label='Score <'
    )
    
    

    class Meta:
        model = StudentGrade
        fields = [
            'grade_class_subject',
            'student',
           
        ]

    def filter_by_student_full_name(self, queryset, name, value):
        """
        Custom filter method to search by student's full name (first + last name)
        """
        return queryset.filter(
            Q(student__first_name__icontains=value) |
            Q(student__last_name__icontains=value) |
            Q(student__first_name__istartswith=value) |
            Q(student__last_name__istartswith=value)
        )