from datetime import datetime
from django.views.generic import ListView, TemplateView
from django.shortcuts import render, redirect
from django.urls import reverse
from records.models import AttendanceRecord
from django.contrib import messages
from records.filters.attendance import AttendanceRecordsFilter
from school.models import AcademicYear, GradeClass, AcademicTerm
from typing import Any
from django.utils import timezone

class AttendanceRecordsView(ListView):
    model = AttendanceRecord
    template_name = 'records/attendance/history.html'
    # filterset_class = AttendanceRecordsFilter 
    context_object_name = 'attendance_records'   
    paginate_by= 20  

    def get_queryset(self):
        qs = super().get_queryset().select_related('student', 'class_name', 'academic_year', 'academic_term')
        user = getattr(self.request, 'user', None)
        if not user or not user.is_authenticated:
            return qs.none()
        # If the user is assigned as a class teacher, restrict to their class
        try:
            grade_class = GradeClass.objects.get(class_teacher=user)
            return qs.filter(class_name=grade_class)
        except GradeClass.DoesNotExist:
            # Allow admins/staff to see all; otherwise, hide data
            if user.is_superuser or getattr(user, 'is_staff', False):
                return qs
            return qs.none()


class MarkAttendanceView(TemplateView):
    template_name = 'records/attendance/mark.html'
    model = AttendanceRecord
    redirect_url = 'records:mark-attendance'
    paginate_by = 10  # Students per page

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        teacher = self.request.user

        # Get the teacher's assigned class
        try:
            grade_class = GradeClass.objects.get(class_teacher=teacher)
        except GradeClass.DoesNotExist:
            messages.error(self.request, "You are not assigned as a class teacher.")
            return context  # Will redirect in get/post

        # Get attendance date
        date_str = self.request.GET.get('date', timezone.now().strftime('%Y-%m-%d'))
        try:
            attendance_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            messages.error(self.request, "Invalid date format.")
            attendance_date = timezone.now().date()

        # Get academic year and term
        try:
            academic_year = AcademicYear.objects.get(
                start_date__lte=attendance_date,
                end_date__gte=attendance_date
            )
            academic_term = AcademicTerm.objects.get(
                academic_year=academic_year,
                start_date__lte=attendance_date,
                end_date__gte=attendance_date
            )
        except (AcademicYear.DoesNotExist, AcademicTerm.DoesNotExist):
            messages.error(self.request, "No active academic year or term for the selected date.", extra_tags='danger')
            return context

        # Get students with pagination
        students = grade_class.student.all().order_by('last_name')
       

        # Fetch existing attendance records
        existing_records = AttendanceRecord.objects.filter(
            class_name=grade_class,
            academic_year=academic_year,
            academic_term=academic_term,
            date=attendance_date
        ).select_related('student')
        attendance_dict = {record.student.id: record.status for record in existing_records}

        # Update context
        context.update({
            'grade_class': grade_class,
            'students': students,
            'attendance_date': attendance_date,
            'academic_year': academic_year,
            'academic_term': academic_term,
            'attendance_dict': attendance_dict,
        })
        return context

    def post(self, request, *args, **kwargs):
        teacher = request.user
        # Get the teacher's assigned class
        try:
            grade_class = GradeClass.objects.get(class_teacher=teacher)
        except Exception as e:
            messages.error(request, "You are not assigned as a class teacher.", extra_tags='danger')
            return redirect('school:class-teacher-dashboard')

        # Get attendance date
        date_str = request.GET.get('date', timezone.now().strftime('%Y-%m-%d'))
        try:
            attendance_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            messages.error(request, "Invalid date format.")
            return redirect(self.redirect_url)

        # Get academic year and term
        try:
            academic_year = AcademicYear.objects.get(
                start_date__lte=attendance_date,
                end_date__gte=attendance_date
            )
            academic_term = AcademicTerm.objects.get(
                academic_year=academic_year,
                start_date__lte=attendance_date,
                end_date__gte=attendance_date
            )
        except (AcademicYear.DoesNotExist, AcademicTerm.DoesNotExist):
            messages.error(request, "No active academic year or term for the selected date.", extra_tags='danger')
            return redirect(self.redirect_url)

        students = grade_class.student.all().order_by('last_name', 'first_name')

        # Process attendance
        for student in students:
            status = request.POST.get(f'status_{student.id}')
            if status in ['PRESENT', 'ABSENT', 'EXCUSED']:
                AttendanceRecord.objects.update_or_create(
                    class_name=grade_class,
                    academic_year=academic_year,
                    academic_term=academic_term,
                    student=student,
                    date=attendance_date,
                    defaults={
                        'status': status,
                        'recorded_by': teacher,
                    }
                )
        messages.success(request, f"Attendance for {grade_class} on {attendance_date} has been saved.", extra_tags='success')
        # After saving, redirect to attendance history so the form is cleared and user can view records
        return redirect('records:attendance-records')