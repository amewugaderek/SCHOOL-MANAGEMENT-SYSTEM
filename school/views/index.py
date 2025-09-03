from django.shortcuts import get_object_or_404
from django.views.generic import TemplateView, DetailView

from account.models import Student
from school.models import GradeClass, GradeClassSubject, Subject


class IndexView(TemplateView):
    template_name = 'school/index.html'


class ClassTeacherDashboardView(TemplateView):
    template_name = 'school/dashboard/class_teacher.html'


class SubjectTeacherDashboardView(TemplateView):
    template_name = 'school/dashboard/subject_teacher.html'


class MyClassesView(TemplateView):
    template_name = 'school/teachers/myclass.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Accessing the request session
        user_id = self.request.session.get('user_id')

        # Defensive: handle case where session may not have user_id
        if not user_id:
            context['error'] = 'User not logged in or session expired.'
            context['my_class'] = None
            return context

        # Safely fetch the class assigned to the teacher
        try:
            my_class = GradeClassSubject.objects.filter(subject_teacher_id=user_id)
        except GradeClassSubject.DoesNotExist:
            context['my_class'] = None
        context['my_class'] = my_class
        return context


class SubjectStudentListView(DetailView):
    model = GradeClass
    context_object_name = 'grade_class'
    template_name = 'school/teachers/class_students.html'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        subject_slug = self.kwargs.get('subject_slug')

        # Get a single GradeClassSubject instance using slug on the related subject
        my_class = get_object_or_404(
            GradeClassSubject.objects.select_related('grade_class', 'subject'),
            subject__slug=subject_slug,
            grade_class=self.get_object()
        )

        # Use the foreign key to get all students in that grade_class
        context['subject'] = my_class.subject
        context['students'] = my_class.grade_class.student.all()
        context['grade_class_subject'] = my_class  # optional, if you need academic_year etc.
        return context




