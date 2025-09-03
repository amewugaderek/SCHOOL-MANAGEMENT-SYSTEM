import django_filters
from django import forms

from school.models.GradeClass import GradeClass, GradeChoices
from school.models.Subject import Subject


# GradeClassFilter aids in filtering Grade Class via class_name, class_teacher and grade
class GradeClassFilter(django_filters.FilterSet):
    # Lookups facilitate data filtering based on an array of conditions like exact or partial matches, and ranges.
    class_name = django_filters.CharFilter(
        field_name='class_name',
        lookup_expr='icontains',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    class_teacher = django_filters.CharFilter(
        field_name='class_teacher',
        lookup_expr='icontains',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    grade = django_filters.ChoiceFilter(
        field_name='grade',
        choices=GradeChoices,
        lookup_expr='exact',
        label = 'Grade Level',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = GradeClass
        fields = ['class_name', 'class_teacher', 'grade']

class SubjectFilter(django_filters.FilterSet):
    subject_name = django_filters.CharFilter(
        field_name= 'subject_name',
        lookup_expr= 'exact',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    class Meta:
        model = Subject
        fields = ['subject_name']