import json
from django.utils import timezone

from django.views.decorators.http import require_POST
from django.contrib import messages
from django.urls import reverse
from django.views.generic import DetailView
from account.models import EmergencyContact, PickUpPerson
from account.models.MedicalCodition import MedicalCondition
from account.models.Student import Student
from account.models.Guardian import Guardian
from django.http import JsonResponse
from django_filters.views import FilterView
from django.shortcuts import render, get_object_or_404, redirect
from django.db import transaction

from school.models import GradeClass
from school.models.GradeClass import GradeChoices
from config.utils import logger
from school.models.Admission import Admission
from school.forms.studentAdmission import StudentRegistrationForm


class AdmissionListView(FilterView):
    model = Admission
    template_name = 'admission/list.html'
    context_object_name = 'admissions'

    # filterset_class = GradeClassFilter




    def get_context_data(self, **kwargs):
        """Add custom form and additional context data to the view."""
        context = super().get_context_data(**kwargs)
        # context['form'] = GradeClassForm()
        return context


def student_admission(request):
    if request.method == 'POST':
        try:
            # Parse JSON request
            data = json.loads(request.body)
            logger.info("Received admission data for student: %s %s",
                        data.get("first_name"), data.get("last_name"))

            # Validate required fields
            required_fields = ['first_name', 'last_name', 'date_of_birth', 'gender', 'class_name']
            if not all(data.get(field) for field in required_fields):
                return JsonResponse({
                    'status': 'error',
                    'message': 'Missing required fields'
                }, status=400)

            with transaction.atomic():
                # Create Student
                student = create_student(data)

                # Create related records
                create_admission(student, data)
                create_guardian(student, data)
                create_emergency_contact(student, data)
                create_medical_info(student, data)
                create_pickup_persons(student, data)

            logger.info("Successfully registered student ID: %s", student.id)
            return JsonResponse({
                'status': 'success',
                'message': 'Registration completed successfully!',
                'student_id': student.id,
            })

        except json.JSONDecodeError:
            logger.error("Invalid JSON data received")
            return JsonResponse({
                'status': 'error',
                'message': 'Invalid JSON data'
            }, status=400)

        except Exception as e:
            logger.error("Admission error: %s", str(e), exc_info=True)
            return JsonResponse({
                'status': 'error',
                'message': f'Registration failed: {str(e)}'
            }, status=500)

    return render(request, 'admission/register.html', {
        'form': StudentRegistrationForm()
    })


# Helper functions for creating related records
def create_student(data):
    return Student.objects.create(
        first_name=data.get("first_name"),
        middle_name=data.get("middle_name"),
        last_name=data.get("last_name"),
        date_of_birth=data.get("date_of_birth"),
        gender=data.get("gender"),
        language_spoken=data.get("language_spoken"),
        religion=data.get("religion"),
        previous_school=data.get("previous_school"),
        bus_stop_location=data.get("bus_stop_location"),
        nationality=data.get("nationality"),
        profile_pic=None
    )

# TODO: previous grade level
def create_admission(student, data):
    return Admission.objects.create(
        student=student,
        status="PENDING",
        class_name=data.get("class_name"),
    )


def create_guardian(student, data):
    return Guardian.objects.create(
        student=student,
        name=data.get("guardian_name", "").strip(),
        phone=data.get("guardian_phone", "").strip(),
        email=data.get("guardian_email", "").strip(),
        relationship=data.get("guardian_relationship", "").strip(),
        address=data.get("guardian_address", "").strip(),
    )


def create_emergency_contact(student, data):
    return EmergencyContact.objects.create(
        student=student,
        name=data.get("emergency_contact_name", "").strip(),
        phone=data.get("emergency_contact_phone", "").strip(),
        relationship=data.get("emergency_relationship", "").strip(),
        address=data.get("emergency_contact_address", "").strip(),
    )

def create_medical_info(student, data):
    return MedicalCondition.objects.create(
        student=student,
        has_medical_condition=data.get("medical_condition"),
        condition_details=data.get("medical_condition_details"),
        physical_disability=data.get("physical_disability"),
        allergies=data.get("allergies"),
    )

def create_pickup_persons(student, data):
    pickup_persons = []
    for i in range(1, 3):
        if data.get(f'pick_up_person_{i}'):
            pickup_persons.append(
                PickUpPerson(
                    student=student,
                    name=data.get(f'pick_up_person_{i}'),
                    phone=data.get(f'pick_up_person_{i}_phone'),
                    relationship=data.get(f'pick_up_person_{i}_relationship')
                )
            )
    if pickup_persons:
        PickUpPerson.objects.bulk_create(pickup_persons)


def upload_profile_pic(request):
    if request.method == 'POST':
        try:
            student_id = request.POST.get('student_id')
            if not student_id:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Student ID is required'
                }, status=400)

            student = Student.objects.get(id=student_id)

            # Handle file uploads
            file_fields = {
                'profile_pic': 'profile_photo',
                'medical_report': 'medical_report',
                'birth_certificate': 'birt_certificate',
                'nhis_card': 'nhis_card',
                'termly_report': 'termly_report'
            }

            for field, file_key in file_fields.items():
                if file_key in request.FILES:
                    setattr(student, field, request.FILES[file_key])

            student.save()
            logger.info("Successfully uploaded files for student ID: %s", student_id)
            return JsonResponse({
                'status': 'success',
                'message': 'Files uploaded successfully!'
            })

        except Student.DoesNotExist:
            logger.error("Student not found with ID: %s", student_id)
            return JsonResponse({
                'status': 'error',
                'message': 'Student not found'
            }, status=404)

        except Exception as e:
            logger.error("File upload error: %s", str(e), exc_info=True)
            return JsonResponse({
                'status': 'error',
                'message': f'File upload failed: {str(e)}'
            }, status=500)

    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request method'
    }, status=400)


class AdmissionDetailView(DetailView):
    model = Admission
    template_name = 'admission/details.html'
    context_object_name = 'admission'

    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        return redirect('permission_denied')

    def get_queryset(self):
        # Optimize queries without altering model
        return Admission.objects.select_related('student').prefetch_related(
            'student__guardians',
            'student__emergency_contacts',
            'student__medical_condition',
            'student__pickup_person'
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        admission = self.get_object()
        context['student'] = admission.student
        context['guardian'] = admission.student.guardians.first()
        context['emergency_contact'] = admission.student.emergency_contacts.first()
        context['medical_info'] = admission.student.medical_condition
        context['pickup_persons'] = admission.student.pickup_person.all()
        context['available_classes'] = GradeClass.objects.all()
        return context


    def post(self, request, *args, **kwargs):
        admission = self.get_object()
        action = request.POST.get('action')

        if action not in ['approve', 'reject']:
            messages.error(request, 'Invalid action specified')
            return redirect(reverse('admission:detail', kwargs={'slug': admission.slug}))

        try:
            if action == 'approve':
                admission.status = 'APPROVED'
                admission.approved_by = request.user
                admission.save()
                messages.success(request, f'Admission for {admission.student} approved.')
            elif action == 'reject':
                admission.status = 'REJECTED'
                admission.comments = request.POST.get('rejection_reason', '')
                admission.save()
                messages.success(request, f'Admission for {admission.student} rejected.')
        except Exception as e:
            messages.error(request, f'Error processing request: {str(e)}')

        return redirect(reverse('admission:detail', kwargs={'slug': admission.slug}))


@require_POST
@transaction.atomic
def grant_admission(request):
    """Handle admission approval with exam score and class assignment"""
    try:
        data = json.loads(request.body)
        logger.info(f"Admission approval request data: {data}")

        required_fields = ['admission_id', 'student_id', 'admitted_class_id', 'exam_score']
        if not all(data.get(field) for field in required_fields):
            return JsonResponse(
                {'error': 'All fields (Admission, Student, Admitted Class, exam_score) are required.'},
                status=400
            )

        admission_id = data['admission_id']
        student_id = data['student_id']
        admitted_class_id = data['admitted_class_id']
        examination_score = data['exam_score']

        try:
            exam_score = float(examination_score)
            if not (0 <= exam_score <= 100):
                return JsonResponse({'error': 'Examination score must be between 0 and 100'}, status=400)
        except (ValueError, TypeError):
            return JsonResponse({'error': 'Invalid examination score format. Must be a number.'}, status=400)

        # Fetch objects
        student = get_object_or_404(Student, id=student_id)
        admission = get_object_or_404(Admission, id=admission_id)
        admitted_class = get_object_or_404(GradeClass, id=admitted_class_id)

        if student.is_admitted:
            return JsonResponse({'error': f'Student {student.get_full_name()} is already admitted.'}, status=400)

        with transaction.atomic():
            # Update admission
            admission.examination_score = exam_score
            admission.class_name = admitted_class.class_name
            admission.status = "APPROVED"
            admission.approval_date = timezone.now()
            # admission.approved_by =
            admission.save()

            # Update student status
            student.is_admitted = True
            student.current_class = admitted_class.class_name
            student.save()

            # Add student to class
            admitted_class.student.add(student)
            # Optionally update class-wide enrollment date if needed
            if not admitted_class.enrollment_date:
                admitted_class.enrollment_date = timezone.now()
                admitted_class.save()

        logger.info(f"Admission approved for {student.get_full_name()} to {admitted_class.class_name}")
        return JsonResponse({
            'message': f'Admission approved successfully for {student.get_full_name()}',
        }, status=200)

    except json.JSONDecodeError:
        logger.error("Invalid JSON received in admission approval")
        return JsonResponse({'error': 'Invalid JSON format.'}, status=400)
    except Exception as e:
        logger.error(f"Error in admission approval: {str(e)}", exc_info=True)
        return JsonResponse({'error': 'An error occurred while processing admission.'}, status=500)


@require_POST
def reject_admission(request):
    try:
        data = request.POST
        admission_id = data.get('admission_id')
        rejection_reason = data.get('rejection_reason')

        if not admission_id or not rejection_reason:
            return JsonResponse({'error': 'Missing required parameters'}, status=400)

        admission = get_object_or_404(Admission, id=admission_id)
        admission.status = 'REJECTED'
        admission.rejection_reason = rejection_reason
        admission.save()

        return JsonResponse({'message': 'Admission rejected successfully'})

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)