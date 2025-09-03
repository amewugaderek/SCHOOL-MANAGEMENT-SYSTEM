# financial/views.py
from django.contrib import messages
from django.contrib.admin import action
from django.http import Http404
from django.shortcuts import redirect, get_object_or_404
from django.views.generic import ListView
from django_filters.views import FilterView

from config.utils import logger
from financial.filters import StudentFeeFilter
from financial.forms.FeeStructure import FeeStructureForm
from financial.models.FeeStructure import FeeStructure
from school.models import GradeClass


class FeeStructureListView(FilterView):
    model = FeeStructure
    template_name = 'financial/fee_structure/fee_structure.html'
    context_object_name = 'fee_structures'
    filterset_class = StudentFeeFilter

    def get_queryset(self):
        logger.info("Fetching active fee structures.")
        return FeeStructure.objects.select_related(
            'fee_type', 'academic_term'
        ).prefetch_related('grade_level')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        edit_id = self.request.GET.get('edit')
        if edit_id:
            logger.info(f"Editing fee structure with ID: {edit_id}")
            try:
                instance = get_object_or_404(FeeStructure, id=edit_id)
                context['form'] = FeeStructureForm(instance=instance)
                context['is_editing'] = True
                context['edit_fee_structure'] = instance
            except Http404:
                logger.warning(f"Invalid fee structure ID {edit_id} provided for editing.")
                messages.error(self.request, "Invalid fee structure ID provided for editing.")
                context['form'] = FeeStructureForm()
                context['is_editing'] = False
        else:
            logger.info("Rendering empty form for creating new fee structure.")
            context['form'] = FeeStructureForm()
            context['is_editing'] = False
        return context

    def post(self, request, *args, **kwargs):
        logger.info("Processing POST request for fee structure.")
        print("Post request")

        if request.POST.get('action') == 'delete':
            fee_id = request.POST.get('fee_id')
            logger.info(f"Delete action triggered for fee structure ID: {fee_id}")
            try:
                fee = get_object_or_404(FeeStructure, id=fee_id)
                if fee.student_fees.exists():
                    logger.warning(f"Cannot delete fee structure '{fee}' — it has assigned student fees.")
                    messages.error(request, f"Cannot delete '{fee}' as it is assigned to students.")
                else:
                    fee.is_active = False  # Soft delete
                    fee.save()
                    logger.info(f"Fee structure '{fee}' soft deleted by user {request.user.username}")
                    messages.success(request, f"Fee structure '{fee}' deleted successfully.")
            except Http404:
                logger.error(f"Fee structure with ID {fee_id} not found for deletion.")
                messages.error(request, "Fee structure not found.")
            except Exception as e:
                logger.exception(f"Unexpected error deleting fee structure ID {fee_id}: {str(e)}")
                messages.error(request, f"Error deleting fee structure: {str(e)}")
            return redirect('financial:fee_structure')

        # Handle Create or Update
        edit_id = request.POST.get('edit_id')
        instance = None
        if edit_id:
            logger.info(f"Update action triggered for fee structure ID: {edit_id}")
            try:
                instance = get_object_or_404(FeeStructure, id=edit_id)
                form = FeeStructureForm(request.POST, instance=instance)
                action = "updated"
            except Http404:
                logger.warning(f"Invalid fee structure ID {edit_id} provided.")
                messages.error(request, "Invalid fee structure ID provided.")
                return redirect('financial:fee_structure')
        else:
            logger.info("Create action triggered for new fee structure.")
            form = FeeStructureForm(request.POST)
            action = "created"
            print("creating")


        if form.is_valid():
            try:
                fee_structure = form.save()
                logger.info(f"Fee structure '{fee_structure}' {action} successfully by user {request.user.username}")
                messages.success(request, f"Fee structure '{fee_structure}' {action} successfully.")
                print("saved")
                return redirect('financial:fee_structure')
            except Exception as e:
                print("Error: ", e)
                logger.exception(f"Unexpected error while saving fee structure ({action}): {str(e)}")
                messages.error(request, f"An unexpected error occurred while {action} the fee structure.")
                return redirect('financial:fee_structure')
        else:
            logger.warning(f"Form validation failed while trying to {action} a fee structure. Errors: {form.errors}")
            messages.error(request, f"Error {action} fee structure. Please correct the errors below.")
            print("Error (as text):", form.errors.as_text())
            self.object_list = self.get_queryset()
            context = self.get_context_data(form=form, is_editing=bool(edit_id), edit_fee_structure=instance)
            return self.render_to_response(context)




def remove_grade_level(request, fee_id, grade_id):
    fee = get_object_or_404(FeeStructure, id=fee_id)
    grade = get_object_or_404(GradeClass, id=grade_id)
    fee.grade_level.remove(grade)
    messages.success(request, f"Grade level '{grade}' removed from fee structure.")
    return redirect('financial:fee_structure')
