import json

from django.db.models import Q
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

from account.models import MedicalCondition
from account.models.Staff import EducationalBackground
from account.forms.staff import StaffProfileForm
from authentication.models import User
from django.views.generic import ListView, CreateView, DetailView, UpdateView
from django.shortcuts import render
from django.db import transaction
from account.utils import *
from config.utils import is_ajax, logger
from django.contrib import messages

class StaffListView(ListView):
    """list View Class for system user"""
    model = User
    template_name = 'profile/staff/list.html'
    context_object_name = 'staffs'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        """Add custom form and additional context data to the view."""
        context = super().get_context_data(**kwargs)
        return context
    
    def get_queryset(self):
        return super().get_queryset().filter(is_staff=True)

class StaffAddView(CreateView):
    model = User
    form_class = StaffProfileForm
    template_name = 'profile/staff/create.html'
    success_url = reverse_lazy('profile:staff-list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = _("Add New Staff Member")
        context['cancel_url'] = self.success_url
        return context
    
    def form_valid(self, form):
        # Set additional fields before saving
        form.instance.is_staff = True
        form.instance.is_active = True
        form.instance.force_password_change = True
        
        response = super().form_valid(form)
        
        # Add success message
        messages.success(
            self.request,
            _("Successfully added new staff member: %(name)s") % {
                'name': self.object.get_full_name()
            }
        )
        
        return response
    
    def form_invalid(self, form):
        messages.error(
            self.request,
            _("There was an error adding the staff member. Please check the form.")
        )
        return super().form_invalid(form)
    

def staff_add(request):
    """Add new staff member with comprehensive validation and error handling"""
    if request.method == 'POST' and is_ajax(request):
        try:
            logger.info("Received data: %s", request.body)
            data = json.loads(request.body.decode('utf-8'))
            print(data)

            # Validate required fields
            required_fields = [
                'first_name', 'last_name', 'email', 'phone',
                'user_type', 'date_of_birth', 'gender'
            ]
            missing_fields = [field for field in required_fields if not data.get(field)]

            if missing_fields:
                return JsonResponse(
                    {'status': 'error', 'message': f'Missing required fields: {", ".join(missing_fields)}'},
                    status=400
                )

            # Validate email format
            if not validate_email_format(data['email']):
                return JsonResponse(
                    {'status': 'error', 'message': 'Invalid email format'},
                    status=400
                )

            # Check if user already exists
            if User.objects.filter(Q(email=data['email'])).exists():
                return JsonResponse(
                    {'status': 'error', 'message': 'User with this email already exists'},
                    status=409
                )
            if User.objects.filter(Q(phone=data['phone'])).exists():
                return JsonResponse(
                    {'status': 'error', 'message': 'User with this phone already exists'},
                    status=409
                )

            with transaction.atomic():
                # Create user
                user = User.objects.create_user(
                    first_name=data.get("first_name"),
                    last_name=data.get("last_name"),
                    middle_name=data.get("other_name"),
                    date_of_birth=parse_date(data.get("date_of_birth")),
                    gender=data.get("gender"),
                    marital_status=data.get("marital_status"),
                    email=data.get("email"),
                    phone=data.get("phone"),
                    user_type=data.get("user_type"),
                    address=data.get("address"),
                    role=data.get("role"),
                )
                logger.info("User created successfully: %s", user.email)

                # Create related records only if relevant data exists
                if any(data.get(field) for field in ['educational_level', 'institution', 'year_completed']):
                    EducationalBackground.objects.create(
                        user=user,
                        level_of_education=data.get("educational_level"),
                        institution=data.get("institution"),
                        year_completed=data.get("year_completed"),
                        training_courses=data.get("training_courses"),
                    )
                    logger.info("Educational background saved for user: %s", user.email)

               

                if any(data.get(field) for field in ['has_medical_condition', 'condition_details', 'allergies']):
                    MedicalCondition.objects.create(
                        user=user,
                        has_medical_condition=data.get("has_medical_condition", False),
                        condition_details=data.get("condition_details"),
                        allergies=data.get("allergies"),
                    )
                    logger.info("Medical condition saved for user: %s", user.email)

                return JsonResponse({
                    'status': 'success',
                    'message': 'Staff member added successfully!',
                    'staff_id': user.id,
                    'staff_email': user.email,
                })

        except json.JSONDecodeError as e:
            logger.warning("Invalid JSON data: %s", e)
            print("Invalid JSON data:", e)
            return JsonResponse(
                {'status': 'error', 'message': 'Invalid JSON data'},
                status=400
            )
        except ValueError as e:
            logger.error("Data validation error: %s", e)
            print("Data validation error:", e)
            return JsonResponse(
                {'status': 'error', 'message': str(e)},
                status=400
            )

        except Exception as e:
            logger.error("Unexpected error during staff registration: %s", e, exc_info=True)
            print("Unexpected error during staff registration:", e)
            return JsonResponse(
                {'status': 'error', 'message': 'An unexpected error occurred. Please try again.'},
                status=500
            )


    return render(request, 'profile/staff/create.html')


def upload_profile_pic(request):
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        user = User.objects.get(id=user_id)
        print(request.FILES)

        user.profile_pic = request.FILES.get('profile_pic')
        user.save()
        return JsonResponse({'status': 'success', 'message': 'Profile picture uploaded successfully!'})

    return JsonResponse({'status': 'error', 'message': 'Invalid request!'})

class StaffDetailView(DetailView):
    model = User
    template_name = 'profile/staff/detail.html'
    context_object_name = 'staff'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        staff = self.get_object()

        # Safely get related objects
        context['educational_backgrounds'] = staff.educational_backgrounds.all()
        context['financial_information'] = staff.financial_information if hasattr(staff,
                                                                                  'financial_information') else None
        context['medical_condition'] = staff.medical_condition if hasattr(staff, 'medical_condition') else None
        context['active_icon'] = ["settings", "block"]
        return context

    def get_queryset(self):
        return super().get_queryset().select_related(
          
            'medical_condition'
        ).prefetch_related(
            'educational_backgrounds'
        )



class StaffUpdateView(UpdateView):
    model = User
    form_class = StaffProfileForm
    template_name = 'profile/staff/create.html'
    success_url = reverse_lazy('profile:staff-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = _("Update Staff Member")
        context['cancel_url'] = self.success_url
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, _("Successfully updated staff member: %(name)s") % {
            'name': self.object.get_full_name()
        })
        return response

    def form_invalid(self, form):
        messages.error(self.request, _("There was an error updating the staff member. Please check the form."))
        return super().form_invalid(form)


def staff_delete(request, pk):
    """Delete a staff member via POST then redirect to staff list."""
    from django.shortcuts import get_object_or_404, redirect

    if request.method == 'POST':
        staff = get_object_or_404(User, pk=pk, is_staff=True)
        name = staff.get_full_name() or staff.email
        staff.delete()
        messages.success(request, _("Deleted staff member: %(name)s") % {'name': name})
        return redirect('profile:staff-list')

    messages.error(request, _("Invalid request method for deletion."))
    return redirect('profile:staff-list')
