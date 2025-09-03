from django.core.exceptions import ObjectDoesNotExist
from django.http import JsonResponse
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse_lazy
import logging

from account.models import Student
from config.utils import logger
from financial.models.StudentFee import StudentFee
from payments.models import Payment, PaymentFeature
from payments.forms.payment import PaymentForm



class PaymentView(View):
    template_name = 'payment/payment.html'  # Combined template for list and form
    redirect_url = reverse_lazy('payments:payment')
   

    def get(self, request, *args, **kwargs):
        """
        Handle GET request: Display payment list and creation form.
        """
        logger.info(f"User {request.user.username} accessed payment view")

        # Initialize form
        form = PaymentForm()

        # Get payments with filtering
        payments = self.get_filtered_payments(request)

       

        student = Student.objects.filter(is_admitted=True).all()

        context = {
            'form': form,
         
            'active_tab': ['payment', 'manage'],
            'students': student,
            'payment_features': PaymentFeature.objects.all(),

        }
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        """
        Handle POST request: Create a new payment or apply filters.
        """
        logger.info(f"Processing POST request in payment view by user {request.user.username}")

        if request.POST.get('action') == 'filter':
            # Handle filtering (redirect to GET with query params)
            filter_params = {
                'student_id': request.POST.get('student_id', ''),
                'payment_feature_id': request.POST.get('payment_feature_id', ''),
                'payment_method': request.POST.get('payment_method', ''),
                'status': request.POST.get('status', ''),
            }
            logger.info(f"Applying filters by user {request.user.username}: {filter_params}")
            query_string = '&'.join([f"{k}={v}" for k, v in filter_params.items() if v])
            return redirect(f"{self.redirect_url}?{query_string}")

        # Handle payment creation
        form = PaymentForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    payment = form.save(commit=False)
                    payment.academic_term = self.get_current_academic_term()
                    payment.save()
                    logger.info(f"Payment '{payment.reference_number}' created successfully by user {request.user.username}")
                    messages.success(request, f"Payment '{payment.reference_number}' created successfully.", extra_tags="success")
                    return redirect(self.redirect_url)
            except Exception as e:
                logger.error(f"Error creating payment: {str(e)}", exc_info=True)
                messages.error(request, "An unexpected error occurred while creating the payment.", extra_tags="danger")
        else:
            logger.warning(f"Form validation failed for payment creation by user {request.user.username}. Errors: {form.errors.as_text()}")
            messages.error(request, "Error creating payment. Please correct the errors below.", extra_tags="danger")

        # Re-render with form errors and payment list
        payments = self.get_filtered_payments(request)
        paginator = Paginator(payments, self.paginate_by)
        page = request.GET.get('page')
        try:
            payment_list = paginator.page(page)
        except PageNotAnInteger:
            payment_list = paginator.page(1)
        except EmptyPage:
            payment_list = paginator.page(paginator.num_pages)

        context = {
            'form': form,
            'payments': payment_list,
            'active_tab': ['payment', 'manage'],
            'payment_count': paginator.count,
        }
        return render(request, self.template_name, context)

    def get_filtered_payments(self, request):
        """
        Helper method to get filtered payments based on query parameters.
        """
        payments = Payment.objects.all().select_related('student', 'payment_feature', 'academic_term').order_by('-transaction_date')

        # Apply filters from GET parameters
        student_id = request.GET.get('student_id')
        payment_feature_id = request.GET.get('payment_feature_id')
        payment_method = request.GET.get('payment_method')
        status = request.GET.get('status')

        if student_id:
            payments = payments.filter(student__id=student_id)
        if payment_feature_id:
            payments = payments.filter(payment_feature__id=payment_feature_id)
        if payment_method:
            payments = payments.filter(payment_method=payment_method)
        if status:
            payments = payments.filter(status=status)

        return payments

    def get_current_academic_term(self):
        """
        Placeholder method to get the current academic term.
        """
        # Replace with actual logic, e.g.:
        # from school.models import AcademicTerm
        # return AcademicTerm.objects.get(is_current=True)
        raise NotImplementedError("Method to fetch current academic term not implemented.")



def payment_information(request):
    if request.method == 'POST':
        student_id = request.POST.get('student_id')

        if not student_id:
            logger.warning(f"Invalid request: Missing student_id by user {request.user.username}")
            return JsonResponse({
                'status': 'error',
                'message': 'Student ID is required.'
            }, status=400)

        try:
            # Verify student exists
            student = get_object_or_404(Student, id=student_id)

            # Fetch StudentFee records
            student_fees = StudentFee.objects.filter(student=student).select_related(
                'academic_term'
            ).prefetch_related('fee_structure', 'payment')

            if not student_fees.exists():
                logger.info(f"No fee records found for student ID {student_id} by user {request.user.username}")
                return JsonResponse({
                    'status': 'success',
                    'message': 'No fee records found for this student.',
                    'data': []
                }, status=200)

            # Serialize the student fee records using the to_dict method
            fee_data = [fee.to_dict() for fee in student_fees]

            logger.info(f"Retrieved fee records for student ID {student_id} by user {request.user.username}")
            return JsonResponse({
                'status': 'success',
                'message': 'Fee records retrieved successfully.',
                'data': fee_data
            }, status=200)

        except ObjectDoesNotExist:
            logger.warning(f"Student with ID {student_id} not found by user {request.user.username}")
            return JsonResponse({
                'status': 'error',
                'message': 'Student not found.'
            }, status=404)

        except Exception as e:
            logger.error(f"Error fetching fee information for student_id {student_id}: {str(e)}", exc_info=True)
            return JsonResponse({
                'status': 'error',
                'message': 'An unexpected error occurred.'
            }, status=500)

