import json
from django.urls import reverse
from django.views.generic import View, TemplateView, ListView
from django.shortcuts import render, redirect
from django.utils.timezone import datetime
from django.contrib import messages
import csv
from io import StringIO
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.http import Http404

from account.models import Student
from records.filters.Grade import GradeFilter, GradeHistoryFilter
from records.models.grade import GradeScale, GradeType
from records.forms.gradeType import GradeTypeForm
from records.forms.gradeScale import GradeScaleForm
from config.utils import logger
from records.models.studentGrade import StudentGrade
from school.models import AcademicYear, GradeClassSubject, GradeClass, SystemConfiguration, AcademicTerm
from django.utils import timezone
from django.db.models import Q

class GradeSettingsView(TemplateView):
    template_name = 'records/grade/setting.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Add both querysets to context
        context['grade_types'] = GradeType.objects.all()
        context['grade_scales'] = GradeScale.objects.all()

        # Initialize forms
        context['grade_type_form'] = GradeTypeForm()
        context['grade_scale_form'] = GradeScaleForm()
        context['is_editing_grade_type'] = False
        context['is_editing_grade_scale'] = False

        # Check for grade type edit
        edit_grade_type = self.request.GET.get('edit_grade_type')
        if edit_grade_type:
            try:
                instance = get_object_or_404(GradeType, id=edit_grade_type)
                context['grade_type_form'] = GradeTypeForm(instance=instance)
                context['is_editing_grade_type'] = True
                context['editing_grade_type'] = instance
            except Http404:
                messages.error(self.request, "Invalid grade type ID provided for editing.")

        # Check for grade scale edit
        edit_grade_scale = self.request.GET.get('edit_grade_scale')
        if edit_grade_scale:
            try:
                instance = get_object_or_404(GradeScale, id=edit_grade_scale)
                context['grade_scale_form'] = GradeScaleForm(instance=instance)
                context['is_editing_grade_scale'] = True
                context['editing_grade_scale'] = instance
            except Http404:
                messages.error(self.request, "Invalid grade scale ID provided for editing.")

        return context

    def post(self, request, *args, **kwargs):
        form_type = request.POST.get('form_type')
        edit_id = request.POST.get('edit_id')

        # Handle Grade Type Form
        if form_type == 'grade_type':
            instance = None
            if edit_id:
                try:
                    instance = get_object_or_404(GradeType, id=edit_id)
                    form = GradeTypeForm(request.POST, instance=instance)
                    action = "updated"
                except Http404:
                    messages.error(request, "Invalid grade type ID provided.")
                    return redirect('records:grade-setting')
            else:
                form = GradeTypeForm(request.POST)
                action = "created"

            if form.is_valid():
                try:
                    grade_type = form.save()
                    logger.info(f"Grade type '{grade_type.name}' {action} successfully")
                    messages.success(request, f"Grade type {action} successfully.")
                except Exception as e:
                    logger.error(f"Error {action} grade type: {str(e)}", exc_info=True)
                    messages.error(request, f"An error occurred while {action} the grade type.")
            else:
                logger.warning(f"Grade type form validation failed: {form.errors}")
                messages.error(request, "Please correct the errors below.")
                context = self.get_context_data()
                context['grade_type_form'] = form
                context['is_editing_grade_type'] = bool(edit_id)
                context['editing_grade_type'] = instance
                return self.render_to_response(context)

        # Handle Grade Scale Form
        elif form_type == 'grade_scale':
            instance = None
            if edit_id:
                try:
                    instance = get_object_or_404(GradeScale, id=edit_id)
                    form = GradeScaleForm(request.POST, instance=instance)
                    action = "updated"
                except Http404:
                    messages.error(request, "Invalid grade scale ID provided.")
                    return redirect('records:grade-setting')
            else:
                form = GradeScaleForm(request.POST)
                action = "created"

            if form.is_valid():
                try:
                    grade_scale = form.save()
                    logger.info(f"Grade scale '{grade_scale.letter}' {action} successfully")
                    messages.success(request, f"Grade scale {action} successfully.")
                except Exception as e:
                    logger.error(f"Error {action} grade scale: {str(e)}", exc_info=True)
                    messages.error(request, f"An error occurred while {action} the grade scale.")
            else:
                logger.warning(f"Grade scale form validation failed: {form.errors}")
                messages.error(request, "Please correct the errors below.")
                context = self.get_context_data()
                context['grade_scale_form'] = form
                context['is_editing_grade_scale'] = bool(edit_id)
                context['editing_grade_scale'] = instance
                return self.render_to_response(context)

        return redirect('records:grade-setting')

class ReportsView(View):
    template_name = "records/grade/report.html"

    def get(self, request, *args, **kwargs):
        user_id = request.user.id if hasattr(request, 'user') and request.user.is_authenticated else None
        my_subjects = GradeClassSubject.objects.filter(
            subject_teacher_id=user_id,
        ).select_related('grade_class', 'subject') if user_id else GradeClassSubject.objects.none()
        academic_terms = AcademicTerm.objects.all()
        context = {
            'courses': my_subjects,
            'terms': academic_terms,
            'sample_students': [
                {
                    'id': 1,
                    'name': 'John Smith',
                    'student_id': 'S001',
                    'grades': {
                        'exams': [85, 92, 78],
                        'quizzes': [90, 88, 95],
                        'assignments': [87, 91, 89],
                        'participation': 85,
                    },
                    'overall': 87.2,
                },
                {
                    'id': 2,
                    'name': 'Sarah Johnson',
                    'student_id': 'S002',
                    'grades': {
                        'exams': [92, 89, 94],
                        'quizzes': [95, 92, 88],
                        'assignments': [93, 90, 92],
                        'participation': 90,
                    },
                    'overall': 91.5,
                },
                {
                    'id': 3,
                    'name': 'Mike Davis',
                    'student_id': 'S003',
                    'grades': {
                        'exams': [78, 82, 85],
                        'quizzes': [80, 85, 82],
                        'assignments': [85, 88, 86],
                        'participation': 82,
                    },
                    'overall': 83.1,
                },
            ],
            'selected_term': request.GET.get('term', ''),
            'selected_course': request.GET.get('course', ''),
            'report_type': request.GET.get('report_type', ''),
            'current_date': datetime.now().strftime("%B %d, %Y"),
        }
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        # Handle report generation - in a real app, this would generate a PDF
        # For now, we'll just redirect back with the same parameters
        term = request.POST.get('term')
        course = request.POST.get('course')
        report_type = request.POST.get('report_type')
        
        # In a real app, you would generate the report here
        # For example: generate_pdf_report(term, course, report_type)
        
        # Redirect back with the same parameters
        from django.urls import reverse
        from urllib.parse import urlencode
        params = {
            'term': term,
            'course': course,
            'report_type': report_type,
        }
        return redirect(f"{reverse('records:grade-report')}?{urlencode(params)}")


class GradeEntryView(View):
    template_name = 'records/grade/grade_entry.html'

    def get_context(self, request, **kwargs):
        user_id =  request.user.id
        my_subjects = GradeClassSubject.objects.filter(
            subject_teacher_id=user_id,

        ).select_related('grade_class', 'subject')
        grades = GradeType.objects.all()

        selected_course_id = kwargs.get('course_id', request.GET.get('course'))
        selected_course = None
        students = []

        if selected_course_id:
            try:
                selected_course = get_object_or_404(
                    GradeClassSubject,
                    id=selected_course_id,
                    subject_teacher_id=user_id,
                )
                students = selected_course.grade_class.student.all()
            except (ValueError, GradeClassSubject.DoesNotExist):
                messages.error(request, "Invalid or unauthorized course selected.")

        return {

            'courses': my_subjects,
            'students': students,
            'default_grade_types': grades,
            'selected_course': selected_course_id,
            'selected_student': kwargs.get('student_id', request.GET.get('student', '')),
            'grade_type': kwargs.get('grade_type_id', request.GET.get('grade_type', '')),
            'custom_grade_type': kwargs.get('custom_grade_type', request.GET.get('custom_grade_type', '')),
            'score': kwargs.get('score', request.GET.get('score', '')),
            'max_score': kwargs.get('max_score', request.GET.get('max_score', '100')),
            'comments': kwargs.get('comments', request.GET.get('comments', '')),
        }

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name, self.get_context(request))

    # def post(self, request, *args, **kwargs):
    #     print("Request here")
    #     context = self.get_context(
    #         request,
    #         course_id=request.POST.get('course'),
    #         student_id=request.POST.get('student'),
    #         grade_type_id=request.POST.get('grade_type'),
    #         custom_grade_type=request.POST.get('custom_grade_type'),
    #         score=request.POST.get('score'),
    #         max_score=request.POST.get('max_score', '100'),
    #         comments=request.POST.get('comments', '')
    #     )


    #     try:
    #         # Validate required fields
    #         if not all([
    #             request.POST.get('course'),
    #             request.POST.get('student'),
    #             request.POST.get('grade_type'),
    #             request.POST.get('score')
    #         ]):
    #             messages.error(request, "Please fill in all required fields.")
    #             return render(request, self.template_name, context)

    #         # Fetch model instances
    #         student = get_object_or_404(Student, id=request.POST.get('student'))
    #         grade_class_subject = get_object_or_404(
    #             GradeClassSubject,
    #             id=request.POST.get('course'),
    #             subject_teacher_id=request.user.id,
    #         )
    #         grade_type = get_object_or_404(GradeType, id=request.POST.get('grade_type'))
    #         score = float(request.POST.get('score'))
    #         max_score = float(request.POST.get('max_score', '100'))
    #         comments = request.POST.get('comments', '')

    #         # Validate SystemConfiguration
    #         config = SystemConfiguration.load()
    #         if not config.current_session or not config.current_term:
    #             messages.error(request, "Academic year or term not configured.")
    #             return render(request, self.template_name, context)

    #         # Create StudentGrade
    #         StudentGrade.objects.create(
    #             student=student,
    #             grade_class_subject=grade_class_subject,
    #             grade_type=grade_type,
    #             score=score,
    #             max_score=max_score,
    #             comments=comments
    #         )
    #         messages.success(request, "Grade recorded successfully.")
    #         return redirect(f"{reverse('records:grade-entry')}?course={request.POST['course']}")
    #     except (ValueError, Student.DoesNotExist, GradeClassSubject.DoesNotExist, GradeType.DoesNotExist):
    #         logger.error("Error saving grade: Invalid input.", exc_info=True)
    #         messages.error(request, "Invalid input provided.")
    #         return render(request, self.template_name, context)
    #     except ValueError as e:
    #         logger.error(f"Error saving grade: {str(e)}", exc_info=True)
    #         messages.error(request, str(e))
    #         return render(request, self.template_name, context)


class GradeSubmitView(View):
    def post(self, request, *args, **kwargs):
        if not request.POST:
            return JsonResponse({'error': 'Empty form data'}, status=400)
            
        data = request.POST
        print(data)
        try:
            # Validate required fields
            required_fields = ['course', 'student', 'grade_type', 'score']
            if not all(request.POST.get(field) for field in required_fields):
                messages.error(request, "Please fill in all required fields.")
                return redirect(reverse('records:grade-entry'))

            # Fetch model instances
            student = get_object_or_404(Student, id=request.POST['student'])
            grade_class_subject = get_object_or_404(
                GradeClassSubject,
                id=data.get('course'),
                subject_teacher_id=request.user.id,
            )
            # grade_type will be resolved below (supports custom type)
            score = float(request.POST['score'])
            # Use 100 as default if max_score is missing or empty
            max_score = float(request.POST.get('max_score') or 100)
            comments = request.POST.get('comments', '')

            # Validate SystemConfiguration
            config = SystemConfiguration.load()
            if not config.current_session or not config.current_term:
                messages.error(request, "Academic year or term not configured.")
                return redirect(reverse('records:grade-entry'))

            # Determine grade type (handle custom type)
            grade_type_value = request.POST.get('grade_type')
            if grade_type_value == 'custom':
                custom_name = (request.POST.get('custom_grade_type') or '').strip()
                if not custom_name:
                    messages.error(request, "Please provide a name for the custom grade type.")
                    return redirect(f"{reverse('records:grade-entry')}?course={request.POST.get('course','')}")
                # Create or fetch the custom grade type by name
                grade_type, _ = GradeType.objects.get_or_create(name=custom_name, defaults={'weight': 0})
            else:
                grade_type = get_object_or_404(GradeType, id=grade_type_value)

            # Create StudentGrade
            StudentGrade.objects.create(
                student=student,
                subject_teacher=request.user,
                grade_class_subject=grade_class_subject,
                grade_type=grade_type,
                score=score,
                max_score=max_score,
                comments=comments
            )
            
            messages.success(request, "Grade recorded successfully.")
            return redirect(f"{reverse('records:grade-entry')}?course={request.POST['course']}")
            
        except (ValueError, Student.DoesNotExist, 
                GradeClassSubject.DoesNotExist, GradeType.DoesNotExist) as e:
            logger.error(f"Error saving grade: {str(e)}", exc_info=True)
            messages.error(request, f"Invalid input: {str(e)}")
            return redirect(reverse('records:grade-entry'))

def download_grade_template(request):
    template = """
    Student ID,Student Name,Score,Max Score
        S001,John Smith,,100
        S002,Sarah Johnson,,100
        S003,Mike Davis,,100
        """
    
    response = HttpResponse(template, content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="grade_template.csv"'
    return response

class BulkGradeEntryView(View):
    template_name = 'records/grade/bulk_entry.html'
    
    def get(self, request):
        context = self.get_context_data()
        return render(request, self.template_name, context)
    
    def post(self, request):
        if 'parse_data' in request.POST:
            return self.parse_csv_data(request)
        elif 'save_grades' in request.POST:
            return self.save_grades(request)
        return redirect('bulk_grade_entry')
    
    def parse_csv_data(self, request):
        csv_data = request.POST.get('csv_data', '').strip()
        if not csv_data:
            messages.error(request, "Please enter CSV data to parse.")
            return redirect('bulk_grade_entry')

        try:
            # Parse CSV data
            f = StringIO(csv_data)
            reader = csv.DictReader(f)
            parsed_grades = list(reader)
            
            if not parsed_grades:
                messages.error(request, "No valid grade data found in CSV.")
                return redirect('bulk_grade_entry')
                
            # Store in session for preview and saving
            request.session['parsed_grades'] = parsed_grades
            messages.success(request, f"Successfully parsed {len(parsed_grades)} grade entries.")
            
        except Exception as e:
            messages.error(request, f"Failed to parse CSV data: {str(e)}")
        
        return redirect('bulk_grade_entry')
    
    def save_grades(self, request):
        course_id = request.POST.get('course')
        grade_type = request.POST.get('grade_type')
        parsed_grades = request.session.get('parsed_grades', [])
        
        if not course_id or not grade_type or not parsed_grades:
            messages.error(request, "Please select course, grade type, and parse grade data.")
            return redirect('bulk_grade_entry')
        
        try:
            # Here you would actually save to database
            # For each grade in parsed_grades:
            # Grade.objects.create(course_id=course_id, type=grade_type, ...)
            
            messages.success(request, f"Successfully saved {len(parsed_grades)} grades.")
            # Clear session data after save
            if 'parsed_grades' in request.session:
                del request.session['parsed_grades']
                
        except Exception as e:
            messages.error(request, f"Failed to save grades: {str(e)}")
        
        return redirect('bulk_grade_entry')
    
    def get_context_data(self):
        courses = [
            {'id': 1, 'name': 'Mathematics 101', 'code': 'MATH101'},
            {'id': 2, 'name': 'Algebra II', 'code': 'ALG201'},
            {'id': 3, 'name': 'Calculus I', 'code': 'CALC301'},
        ]
        
        grade_types = [
            'Exam', 'Quiz', 'Assignment', 'Project', 'Class Participation',
            'Group Work', 'Homework', 'Lab Work', 'Presentation', 'Midterm', 'Final Exam'
        ]
        
        sample_data = """Student ID,Student Name,Score,Max Score
S001,John Smith,85,100
S002,Sarah Johnson,92,100
S003,Mike Davis,78,100
S004,Emily Brown,94,100
S005,David Wilson,81,100"""
        
        parsed_grades = self.request.session.get('parsed_grades', [])
        
        return {
            'courses': courses,
            'grade_types': grade_types,
            'sample_data': sample_data,
            'parsed_grades': parsed_grades,
        }
    

from django.db.models import Avg, Count, Max, Min
from datetime import datetime, timedelta
from django_filters.views import FilterView


class GradeHistoryView(FilterView):
    template_name = 'records/grade/history.html'
    context_object_name = 'grade_history'
    paginate_by = 20
    filterset_class = GradeHistoryFilter

    def get_queryset(self):
        queryset = StudentGrade.objects.filter(
            grade_class_subject__subject_teacher=self.request.user
        ).select_related(
            'student',
            'grade_type',
            'grade_class_subject',
            'grade_class_subject__subject',
            'grade_class_subject__grade_class'
        ).order_by('-created_at')
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get filter parameters from request
        search_term = self.request.GET.get('search', '')
        selected_course = self.request.GET.get('course', 'all')
        selected_grade_type = self.request.GET.get('grade_type', 'all')
        date_filter = self.request.GET.get('date_filter', 'all')
        
        # Apply filters
        filtered_qs = self.get_queryset()
        
        if search_term:
            filtered_qs = filtered_qs.filter(
                Q(student__first_name__icontains=search_term) |
                Q(student__last_name__icontains=search_term) |
                Q(student__student_id__icontains=search_term)
            )
        
        if selected_course != 'all':
            filtered_qs = filtered_qs.filter(grade_class_subject_id=selected_course)
        
        if selected_grade_type != 'all':
            filtered_qs = filtered_qs.filter(grade_type__name=selected_grade_type)
        
        if date_filter != 'all':
            today = timezone.now().date()
            if date_filter == 'today':
                filtered_qs = filtered_qs.filter(created_at__date=today)
            elif date_filter == 'week':
                start_date = today - timedelta(days=today.weekday())
                filtered_qs = filtered_qs.filter(created_at__date__gte=start_date)
            elif date_filter == 'month':
                filtered_qs = filtered_qs.filter(created_at__month=today.month, created_at__year=today.year)
        
        # Get courses taught by current teacher
        context['courses'] = GradeClassSubject.objects.filter(
            subject_teacher=self.request.user
        ).select_related('subject')
        
        # Get all grade types
        context['grade_types'] = GradeType.objects.values_list('name', flat=True).distinct()
        
        # Add filter values to context
        context.update({
            'search_term': search_term,
            'selected_course': selected_course,
            'selected_grade_type': selected_grade_type,
            'date_filter': date_filter,
            'grade_history': filtered_qs  # This will be paginated by FilterView
        })
        
        # Calculate statistics
        if filtered_qs.exists():
            stats = filtered_qs.aggregate(
                total_entries=Count('id'),
                avg_score=Avg('score'),
                passing_grades=Count('id', filter=Q(score__gte=70)),
                recent_entries=Count('id', filter=Q(created_at__gte=timezone.now()-timedelta(days=7)))
            )
            
            context['stats'] = {
                'total_entries': stats['total_entries'],
                'avg_score': round(stats['avg_score'], 1) if stats['avg_score'] else 0,
                'passing_grades': stats['passing_grades'],
                'recent_entries': stats['recent_entries'],
            }
        else:
            context['stats'] = {
                'total_entries': 0,
                'avg_score': 0,
                'passing_grades': 0,
                'recent_entries': 0,
            }
        
        return context
class GradeManage(FilterView):
    template_name = 'records/grade/manage.html'
    filterset_class = GradeFilter
    paginate_by = 20
    context_object_name = 'grades'

    def get_queryset(self):
        queryset = StudentGrade.objects.filter(
            Q(grade_class_subject__subject_teacher=self.request.user) |
            Q(subject_teacher=self.request.user)
        ).select_related(
            'student',
            'grade_type',
            'grade_class_subject',
            'grade_class_subject__grade_class',
            'grade_class_subject__subject',
            'academic_year',
            'academic_term'
        ).order_by('-created_at')
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get all courses taught by this teacher
        context['courses'] = GradeClassSubject.objects.filter(
            subject_teacher=self.request.user
        ).select_related('grade_class', 'subject')
        
        # Get all academic years and terms for dropdowns
        context['academic_years'] = AcademicYear.objects.filter(is_active=True)
        context['academic_terms'] = AcademicTerm.objects.filter(is_active=True)
        
        # Calculate statistics
        filtered_qs = self.filterset.qs if hasattr(self, 'filterset') else self.get_queryset()
        
        if filtered_qs.exists():
            stats = filtered_qs.aggregate(
                avg_score=Avg('score'),
                min_score=Min('score'),
                max_score=Max('score'),
                count=Count('id')
            )
            
            context['stats'] = {
                'avg_grade': round(stats['avg_score'], 1),
                'min_grade': stats['min_score'],
                'max_grade': stats['max_score'],
                'total_records': stats['count'],
                'high_performers': filtered_qs.filter(score__gte=90).count(),
                'need_attention': filtered_qs.filter(score__lt=70).count(),
            }
        
        return context

class StudentReportView(TemplateView):
    template_name = 'records/grade/student_report.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get student ID from URL
        student_id = self.kwargs.get('student_id')
        
        # Mock terms data
        terms = [
            {'id': "fall2024", 'name': "Fall 2024"},
            {'id': "spring2024", 'name': "Spring 2024"},
            {'id': "fall2023", 'name': "Fall 2023"},
        ]
        
        # Mock student data
        student = {
            'id': student_id,
            'name': "Sarah Johnson",
            'email': "sarah.johnson@school.edu",
            'phone': "(555) 123-4567",
            'grade': "11th Grade",
            'advisor': "Prof. Anderson",
            'enrollment_date': "2023-08-15",
            'gpa': 3.67,
            'overall_average': 91.5,
            'class_rank': 12,
            'total_students': 156,
            'attendance': 96.8,
            'photo': "/static/images/placeholder.svg",
        }
        
        # Mock course grades data
        course_grades = [
            {
                'course_id': "MATH101",
                'course_name': "Mathematics 101",
                'instructor': "Prof. Anderson",
                'current_grade': 91.5,
                'letter_grade': "A-",
                'credits': 3,
                'assessments': [
                    {'type': "Exams", 'average': 89.3, 'count': 3, 'weight': 40},
                    {'type': "Quizzes", 'average': 94.2, 'count': 8, 'weight': 25},
                    {'type': "Assignments", 'average': 92.1, 'count': 12, 'weight': 25},
                    {'type': "Participation", 'average': 88.0, 'count': 1, 'weight': 10},
                ],
                'recent_grades': [
                    {'date': "2024-01-15", 'type': "Quiz", 'score': 95, 'max_score': 100, 'topic': "Quadratic Equations"},
                    {'date': "2024-01-12", 'type': "Assignment", 'score': 88, 'max_score': 100, 'topic': "Problem Set 8"},
                    {'date': "2024-01-10", 'type': "Exam", 'score': 92, 'max_score': 100, 'topic': "Midterm Exam"},
                ],
                'trend': "up",
                'attendance': 98.5,
            },
            # ... other mock course data ...
        ]
        
        # Calculate total credits and weighted GPA
        total_credits = sum(course['credits'] for course in course_grades)
        
        def get_grade_points(grade):
            if grade >= 97: return 4.0
            elif grade >= 93: return 3.7
            elif grade >= 90: return 3.3
            elif grade >= 87: return 3.0
            elif grade >= 83: return 2.7
            elif grade >= 80: return 2.3
            elif grade >= 77: return 2.0
            elif grade >= 73: return 1.7
            elif grade >= 70: return 1.3
            else: return 0.0
        
        weighted_gpa = sum(
            get_grade_points(course['current_grade']) * course['credits'] 
            for course in course_grades
        ) / total_credits
        
        context.update({
            'student': student,
            'terms': terms,
            'selected_term': self.request.GET.get('term', 'fall2024'),
            'course_grades': course_grades,
            'total_credits': total_credits,
            'weighted_gpa': round(weighted_gpa, 2),
        })
        return context