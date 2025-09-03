# GradeClassFilter Documentation

This document explains the purpose of `GradeClassFilter`, how it works, and how to use it in views, templates, and APIs within this project.

## Overview
`GradeClassFilter` is a `django-filter` FilterSet that enables users to filter `GradeClass` records by:
- `class_name` (case-insensitive partial match)
- `class_teacher` (case-insensitive partial match on the teacher's display/username)
- `grade` (exact match using predefined `GradeChoices`)

Location: `school/filters.py`

Related model: `school/models/GradeClass.py` (including `GradeChoices` for all supported grade levels).

## Why it exists (Purpose)
In a school management context, administrators need to quickly locate classes by name, assigned teacher, or grade level. `GradeClassFilter` centralizes this logic and integrates seamlessly with:
- Django class-based views via `django_filters.views.FilterView` (used in this project’s `GradeClassListView`).
- REST APIs via DRF’s `DjangoFilterBackend` (optional usage shown below).

Using a FilterSet ensures:
- Consistent filtering behavior across web pages and APIs.
- Clean, declarative definitions of filterable fields and lookups.
- Built-in validation of incoming filter parameters.

## Fields and Lookups
`GradeClassFilter` defines 3 filters:
- `class_name`: `CharFilter` with `lookup_expr='icontains'`
- `class_teacher`: `CharFilter` with `lookup_expr='icontains'`
- `grade`: `ChoiceFilter` with `lookup_expr='exact'` and `choices=GradeChoices`

Widgets are set to Bootstrap-friendly controls via `forms.TextInput` and `forms.Select` with `class='form-control'`.

Note on field names:
- In the filter definition, ensure the `field_name` values map exactly to the `GradeClass` model fields. The model has `class_name`, `class_teacher`, and `grade` fields. If you notice a leading space in a `field_name` string (e.g., `' grade'`), remove the space so it reads `'grade'`.

## Where it is used
- `school/views/gradeClass.py` → `GradeClassListView` (a `FilterView`) sets `filterset_class = GradeClassFilter`.
  - Template: `templates/system/gradeClass/gradeClass.html` (the page lists classes and shows the filter form).

## How to use in a Django page (FilterView)
Example from `GradeClassListView`:

```python
from django_filters.views import FilterView
from school.models.GradeClass import GradeClass
from school.filters import GradeClassFilter

class GradeClassListView(FilterView):
    model = GradeClass
    template_name = 'system/gradeClass/gradeClass.html'
    context_object_name = 'classes'
    filterset_class = GradeClassFilter
```

When you visit the page, you can filter via URL query parameters, for example:

- Filter by name containing "gold": `?class_name=gold`
- Filter by teacher containing "ama": `?class_teacher=ama`
- Filter by specific grade: `?grade=BASIC_4`
- Combine filters: `?class_name=gold&class_teacher=ama&grade=BASIC_4`

Valid `grade` values are those defined by `GradeChoices` in `GradeClass` (e.g., `CRECHE`, `KG_1`, `BASIC_1` … `SHS_3`).

### Template integration
In your template (e.g., `system/gradeClass/gradeClass.html`), you can render the filter form and results like this:

```django
<form method="get" class="row g-3 mb-3">
  {{ filter.form.non_field_errors }}
  <div class="col-md-4">
    {{ filter.form.class_name.label_tag }}
    {{ filter.form.class_name }}
  </div>
  <div class="col-md-4">
    {{ filter.form.class_teacher.label_tag }}
    {{ filter.form.class_teacher }}
  </div>
  <div class="col-md-4">
    {{ filter.form.grade.label_tag }}
    {{ filter.form.grade }}
  </div>
  <div class="col-12">
    <button type="submit" class="btn btn-primary">Filter</button>
    <a href="{% url 'school:grade-class-list' %}" class="btn btn-secondary">Reset</a>
  </div>
</form>

<ul class="list-group">
  {% for c in classes %}
    <li class="list-group-item">{{ c.grade }} — {{ c.class_name }} (Teacher: {{ c.class_teacher }})</li>
  {% empty %}
    <li class="list-group-item">No classes found.</li>
  {% endfor %}
</ul>
```

The `FilterView` automatically injects `filter` (the FilterSet instance) and the filtered queryset into the context. The results are available under `classes` because `context_object_name = 'classes'`.

## Using it directly with QuerySets
You can also use the filter programmatically:

```python
from school.filters import GradeClassFilter
from school.models.GradeClass import GradeClass

params = {"class_name": "gold", "grade": "BASIC_4"}
qs = GradeClass.objects.all()
filtered = GradeClassFilter(params, queryset=qs).qs
```

## Optional: Using with DRF APIs
If you expose `GradeClass` over a REST API, you can reuse `GradeClassFilter` via DRF’s `DjangoFilterBackend`:

```python
# settings.py
REST_FRAMEWORK = {
    'DEFAULT_FILTER_BACKENDS': ['django_filters.rest_framework.DjangoFilterBackend'],
}
```

```python
# views.py
from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from school.models.GradeClass import GradeClass
from school.filters import GradeClassFilter
from .serializers import GradeClassSerializer

class GradeClassViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = GradeClass.objects.all()
    serializer_class = GradeClassSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = GradeClassFilter
```

API consumers can then call:
- `/api/grade-classes/?class_name=gold`
- `/api/grade-classes/?grade=BASIC_4`
- etc.

## Common pitfalls and tips
- Ensure `django-filter` is installed and added to your environment (`pip install django-filter`).
- Double-check `field_name` strings in the FilterSet map exactly to the model’s field names (no stray spaces).
- For `class_teacher`, this filter uses an `icontains` text input; if you want to filter by teacher ID, switch to `NumberFilter` with `field_name='class_teacher'` and handle it accordingly.
- To change the styling, adjust the widgets in the filter definition.

## Reference: Current implementation (simplified)

```python
import django_filters
from django import forms
from school.models.GradeClass import GradeClass, GradeChoices

class GradeClassFilter(django_filters.FilterSet):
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
        field_name='grade',  # ensure no leading spaces
        choices=GradeChoices,
        lookup_expr='exact',
        label='Grade Level',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = GradeClass
        fields = ['class_name', 'class_teacher', 'grade']
```
