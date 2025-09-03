import json
from django.views.decorators.http import require_POST
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.generic import ListView

from authentication.models import User
from config.utils import logger
from school.filters import GradeClassFilter
from school.forms.gradeClass import GradeClassForm

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.cache import cache
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import UpdateView, DetailView
from django_filters.views import FilterView
from school.forms.gradeClass import GradeClassForm
from school.models import Subject
from school.models.GradeClass import GradeClass
from school.models.GradeClassSubject import GradeClassSubject


class GradeClassListView(FilterView):
    model = GradeClass
    template_name = 'system/gradeClass/gradeClass.html'
    context_object_name = 'classes'
    filterset_class = GradeClassFilter

    def get_context_data(self, **kwargs):
        """Add custom form and additional context data to the view."""
        context = super().get_context_data(**kwargs)
        context['form'] = GradeClassForm()
        return context

    def post(self, request, *args, **kwargs):
        """Handle form submission for creating a new class."""
        form = GradeClassForm(request.POST)
        if form.is_valid():
            class_name = form.cleaned_data['class_name']
            class_teacher = form.cleaned_data['class_teacher']

            # Check if a class with the same name and teacher exists
            if GradeClass.objects.filter(Q(class_name=class_name) & Q(class_teacher=class_teacher)).exists():
                messages.error(request, f"Class '{class_name}' already exists.", extra_tags="danger")
            
            else:
                # Create the GradeClass instance first
                grade_class = form.save()  # This saves the GradeClass to database

                # Now create GradeClassSubject instances for selected subjects
                selected_subjects = form.cleaned_data['subject']
                for subject in selected_subjects:
                    GradeClassSubject.objects.create(
                        grade_class_id=grade_class,
                        subject_id=subject.id
                    )

                messages.success(request, f"Group '{class_name}' added successfully.", extra_tags="success")
                return redirect('school:grade-class-list')  # Ensure correct URL

        # If form is invalid, re-render the page with errors
        return self.get(request, *args, **kwargs)



class GradeClassUpdateView(UpdateView):
    model = GradeClass
    template_name = 'system/gradeClass/update.html'
    form_class = GradeClassForm
    success_url = reverse_lazy('group:list')

    def form_valid(self, form):
        messages.success(self.request, f"Group '{form.instance.name}' updated successfully.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)  # Use 'super()' to avoid recursion
        context['form_role'] = GradeClassForm()  # Add the GroupRoleForm to the context
        return context


class GradeClassDetailView(DetailView):
    model = GradeClass
    template_name = 'system/gradeClass/details.html'
    context_object_name = 'grade_class'


    def get_context_data(self, **kwargs):
        """Add custom context data."""
        context = super().get_context_data(**kwargs)
        gradeClass = self.get_object()
        context["active_icon"] = ["settings", "block"]
        context['available_teachers'] = User.objects.filter(Q(user_type="TEACHING")).all()

        # Get all subjects that are not assigned to the grade class
        assigned_subjects = GradeClassSubject.objects.filter(grade_class_id=gradeClass.id)
        assigned_subject_ids = assigned_subjects.values_list('subject_id', flat=True)

        context['available_subjects'] = Subject.objects.exclude(id__in=assigned_subject_ids)
        return context

    def get_queryset(self):
        """Override to filter queryset based on user permissions."""
        # Example: Filter based on user permissions or other criteria
        return super().get_queryset().prefetch_related(
            'subjects',
        )

@require_POST
def assign_teacher(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            subject_id = data.get('subject_id')
            teacher_id = data.get('teacher_id')
            grade_class_id = data.get('gradeClass_id')

            # Log the received data for debugging
            logger.debug(f"Received data: subject_id={subject_id}, teacher_id={teacher_id}, grade_class_id={grade_class_id}")

            if not all([subject_id, teacher_id, grade_class_id]):
                missing_fields = [field for field, value in {'subject_id': subject_id, 'teacher_id': teacher_id, 'grade_class_id': grade_class_id}.items() if not value]
                error_message = f"Missing data: {', '.join(missing_fields)}"
                logger.warning(error_message)
                return JsonResponse({'error': error_message}, status=400)

            class_subject = get_object_or_404(GradeClassSubject, id=subject_id, grade_class_id=grade_class_id)
            teacher = get_object_or_404(User, id=teacher_id)

            class_subject.subject_teacher = teacher
            class_subject.save()

            logger.info(f"Teacher {teacher.get_full_name()} assigned to subject {class_subject.subject.name} in class {class_subject.grade_class.class_name}.")

            # Success response with appropriate status code
            return JsonResponse({'message': 'Teacher assigned successfully'}, status=200)

        except json.JSONDecodeError:
            logger.error("Failed to parse request body as JSON.")
            return JsonResponse({'error': 'Invalid JSON format.'}, status=400)

        except ObjectDoesNotExist as e:
            logger.error(f"Error: {str(e)}")
            return JsonResponse({'error': 'ClassSubject or Teacher not found.'}, status=404)

        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            return JsonResponse({'error': 'An error occurred while assigning the teacher.'}, status=500)

    else:
        logger.warning("Invalid request method: expected POST.")
        return JsonResponse({'error': 'Invalid request method. Only POST requests are allowed.'}, status=405)

@require_POST
def assign_subject(request):
    try:
        data = json.loads(request.body)
        print("Data: ", data)
        grade_class_id = data.get('grade_class_id')
        subject_ids = data.get('subjects')

        logger.debug(f"Received data: grade_class_id={grade_class_id}, subjects={subject_ids}")

        if not grade_class_id or not subject_ids:
            return JsonResponse({'error': 'Missing grade_class_id or subjects list.'}, status=400)

        created_subjects = []
        for subject_id in subject_ids:
            subject = get_object_or_404(Subject, id=subject_id)

            # Check for duplicates if needed (optional)
            exists = GradeClassSubject.objects.filter(grade_class_id=grade_class_id, subject=subject).exists()
            if not exists:
                gcs = GradeClassSubject.objects.create(
                    grade_class_id=grade_class_id,
                    subject=subject
                )
                created_subjects.append(gcs.subject.name)
            else:
                logger.info(f"Subject {subject.name} already assigned to class {grade_class_id}, skipping.")

        logger.info(f"Assigned subjects to class {grade_class_id}: {created_subjects}")

        return JsonResponse({'message': 'Subjects assigned successfully.'}, status=200)

    except json.JSONDecodeError:
        logger.error("Failed to parse request body as JSON.")
        return JsonResponse({'error': 'Invalid JSON format.'}, status=400)

    except ObjectDoesNotExist as e:
        logger.error(f"Error: {str(e)}")
        return JsonResponse({'error': 'Subject or Class not found.'}, status=404)

    except Exception as e:
        logger.exception("Unexpected error occurred during subject assignment.")
        return JsonResponse({'error': 'An error occurred while assigning subjects.'}, status=500)

@require_POST
def remove_subject(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            print("Data: ",data)
            subject_id = data.get('subject_id')
            grade_class_id = data.get('grade_class_id')

            if not subject_id or not grade_class_id:
                return JsonResponse({'error': 'Both subject_id and grade_class_id are required.'}, status=400)

            # Attempt to fetch the GradeClassSubject
            try:
                class_subject = GradeClassSubject.objects.get(
                    grade_class_id=grade_class_id,
                    id=subject_id
                )
            except GradeClassSubject.DoesNotExist:
                return JsonResponse({'error': 'Subject assignment not found for this class.'}, status=404)

            class_subject.delete()

            return JsonResponse({'message': 'Subject removed successfully.'}, status=200)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON format.'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request method. Only POST allowed.'}, status=405)


@require_POST
def assign_class_teacher(request):
    """Assign a class teacher to a GradeClass if not already assigned elsewhere."""
    try:
        data = json.loads(request.body)
        print("Data: ", data)

        teacher_id = data.get('teacher_id')
        grade_class_id = data.get('grade_class_id')

        if not teacher_id or not grade_class_id:
            return JsonResponse({'error': 'Both teacher_id and grade_class_id are required.'}, status=400)

        # Get teacher and class
        teacher = get_object_or_404(User, id=teacher_id)
        grade_class = get_object_or_404(GradeClass, id=grade_class_id)

        # Check if teacher is already assigned to another class
        existing_class = GradeClass.objects.filter(class_teacher=teacher).exclude(id=grade_class.id).first()
        if existing_class:
            return JsonResponse({
                'error': f'{teacher.get_full_name()} is already assigned to {existing_class.class_name}.'
            }, status=400)

        # Assign and save
        grade_class.class_teacher = teacher
        grade_class.save()

        return JsonResponse({'message': 'Class teacher assigned successfully.'}, status=200)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON format.'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)