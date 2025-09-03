from django.contrib import messages
from django.db import transaction
from django.shortcuts import render, redirect
from django.views.generic import ListView, View

from account.models import Student
from config.utils import logger
from financial.models import FeeStructure, FeeType
from financial.models.StudentFee import StudentFee
from school.models.GradeClass import GradeClass
from school.models.SystemConfiguration import SystemConfiguration


class StudentFeeAssignmentView(View):
    template_name = 'financial/fees/student_fee_assignment.html'

    def get(self, request, *args, **kwargs):
        try:
            config = SystemConfiguration.load()
            if not config or not config.current_term:
                logger.warning("System configuration or current term missing.")
                messages.error(request, "No current academic term configured.", extra_tags="danger")
                return render(request, self.template_name, {'error': 'No current academic term configured.'})

            current_term = config.current_term
            # Fetch assignments with related data
            student_fees = StudentFee.objects.filter(
                academic_term=current_term
            )

            # this to show the fee structure and types overview
            fee_structure = FeeStructure.objects.all()
            fee_types = FeeType.objects.all()

            context = {
                'student_fees': student_fees,
                'current_term': current_term,
                'fee_structure': fee_structure,
                'fee_types': fee_types,

                'fees_generated': student_fees.exists(),
            }
        except Exception as e:
            logger.error(f"Error in StudentFeeAssignmentView GET: {str(e)}", exc_info=True)
            messages.error(request, "An error occurred while loading fee assignments.", extra_tags="danger")
            context = {'error': 'An error occurred.'}

        return render(request, self.template_name, context)


    def post(self, request, *args, **kwargs):
        try:
            config = SystemConfiguration.load()
            if not config or not config.current_term:
                logger.warning("System configuration or current term missing.")
                messages.error(request, "No current academic term configured.", extra_tags="danger")
                return redirect('financial:student-fee-assignment')

            current_term = config.current_term
            regenerate = request.POST.get('regenerate', 'false') == 'true'

            with transaction.atomic():
                if regenerate:
                    # Delete existing assignments for the term
                    StudentFee.objects.filter(academic_term=current_term).delete()
                    logger.info(f"Deleted existing fee assignments for term {current_term}")

                assignments_to_create = []
                for grade in GradeClass.objects.all():
                    students = Student.objects.filter(is_admitted=True)
                    fee_structures = FeeStructure.objects.filter(
                        grade_level=grade, academic_term=current_term,
                    ).select_related('fee_type')

                    for student in students:
                        for fs in fee_structures:
                            # Skip if assignment exists and not regenerating
                            if not regenerate and StudentFee.objects.filter(
                                    student=student, fee_structure=fs, academic_term=current_term
                            ).exists():
                                continue

                            # Create the StudentFee instance
                            student_fee = StudentFee(
                                student=student,
                                academic_term=current_term,
                                status='PENDING'
                            )
                            student_fee.save()  # Save the instance first

                            # Now set the many-to-many relationship
                            student_fee.fee_structure.set([fs])  # Use set() to establish the relationship

                            assignments_to_create.append(student_fee)

                # Bulk create assignments if needed
                if assignments_to_create:
                    logger.info(f"Created {len(assignments_to_create)} fee assignments for term {current_term}")
                    messages.success(request, f"Successfully generated {len(assignments_to_create)} fee assignments.",
                                     extra_tags="success")
                else:
                    messages.info(request, "No new fee assignments were needed.", extra_tags="info")

        except Exception as e:
            logger.error(f"Error in StudentFeeAssignmentView POST: {str(e)}", exc_info=True)
            messages.error(request, f"Failed to generate fee assignments: {str(e)}", extra_tags="danger")

        return redirect('financial:student-fee-assignment')

class StudentFeeView(ListView):
    """"""
    model = StudentFee
    template_name = "financial/fees/fees.html"
    context_object_name = 'student_fees'
