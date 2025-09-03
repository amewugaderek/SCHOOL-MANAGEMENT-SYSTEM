from django.views.generic import ListView, DetailView
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.db import transaction

from account.models.Student import Student
from school.models.GradeClass import GradeClass


class StudentListView(ListView):
    """list View Class for system user"""
    model = Student
    template_name = 'profile/student/list.html'
    context_object_name = 'students'

    def get_context_data(self, **kwargs):
        """Add custom form and additional context data to the view."""

        context = super().get_context_data(**kwargs)

        return context

    def get_queryset(self):
        return super().get_queryset().filter(
            is_admitted=True)
        # ).prefetch_related(
        #     'gradeclass_set',
        #     'gradeclass_set__enrollment_set'
        # ).order_by('last_name', 'first_name')


class StudentDetailView(DetailView):
    """Detail View Class for system user"""
    model = Student
    template_name = 'profile/student/detail.html'
    context_object_name = 'student'

    def get_context_data(self, **kwargs):
        """Add custom form and additional context data to the view."""
        student = self.get_object()
        context = super().get_context_data(**kwargs)
        # Safely fetch a single enrolled class if available (first if multiple)
        context['enrolled_classes'] = student.enrolled_classes.first()
        # Expose admission if present for template usage
        context['admission'] = getattr(student, 'admission', None)
        # Provide available classes for enrollment UI
        context['available_classes'] = GradeClass.objects.all()
        return context

    def get_queryset(self):
        """Optimize database queries for student detail view"""
        return super().get_queryset().prefetch_related(
            'guardians',  # assuming this is the related_name
            'emergency_contacts',
            'medical_condition',
            'pickup_person'
        )



@require_POST
@transaction.atomic
def enroll_student_in_class(request):
    """Enroll a student into a GradeClass via AJAX JSON request."""
    try:
        import json
        data = json.loads(request.body)
        student_id = data.get('student_id')
        grade_class_id = data.get('grade_class_id')

        if not student_id or not grade_class_id:
            return JsonResponse({'error': 'student_id and grade_class_id are required.'}, status=400)

        student = get_object_or_404(Student, id=student_id)
        grade_class = get_object_or_404(GradeClass, id=grade_class_id)

        # If already enrolled, return success to keep UX smooth
        if grade_class.student.filter(id=student.id).exists():
            return JsonResponse({'message': 'Student already enrolled in this class.'}, status=200)

        grade_class.student.add(student)

        # Set enrollment date if missing
        if not grade_class.enrollment_date:
            from django.utils import timezone
            grade_class.enrollment_date = timezone.now()
            grade_class.save()

        return JsonResponse({'message': 'Student enrolled successfully.'}, status=200)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
