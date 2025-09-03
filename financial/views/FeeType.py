from django.contrib import messages
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView
from config.utils import logger
from financial.forms.FeeType import FeeTypeForm
from financial.models.FeeType import FeeType



class FeeTypeListView(ListView):
    model = FeeType
    template_name = 'financial/fee_type/fee_type.html'
    context_object_name = 'fee_types'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        edit_id = self.request.GET.get('edit')
        if edit_id:
            try:
                instance = get_object_or_404(FeeType, id=edit_id)
                context['form'] = FeeTypeForm(instance=instance)
                context['is_editing'] = True
                context['edit_fee_type'] = instance
            except Http404:
                messages.error(self.request, "Invalid fee type ID provided for editing.")
                context['form'] = FeeTypeForm()
                context['is_editing'] = False
        else:
            context['form'] = FeeTypeForm()
            context['is_editing'] = False
        return context

    def post(self, request, *args, **kwargs):
        edit_id = request.POST.get('edit_id')
        instance = None
        if edit_id:
            try:
                instance = get_object_or_404(FeeType, id=edit_id)
                form = FeeTypeForm(request.POST, instance=instance)
                action = "updated"
            except Http404:
                messages.error(request, "Invalid fee type ID provided.")
                return redirect('financial:fee_type')
        else:
            form = FeeTypeForm(request.POST)
            action = "created"

        if form.is_valid():
            try:
                fee_type = form.save()
                logger.info(f"Fee type '{fee_type.name}' {action} successfully by user {request.user.username}")
                messages.success(request, f"Fee type '{fee_type.name}' {action} successfully.")
                return redirect('financial:fee_type')
            except Exception as e:
                logger.error(f"Error {action} fee type: {str(e)}", exc_info=True)
                messages.error(request, f"An unexpected error occurred while {action} the fee type.")
                return redirect('financial:fee_type')
        else:
            logger.warning(f"Form validation failed for {action}: {str(form.errors)}")
            messages.error(request, f"Error {action} fee type. Please correct the errors below.")
            self.object_list = self.get_queryset()
            context = self.get_context_data(form=form, is_editing=bool(edit_id), edit_fee_type=instance)
            return self.render_to_response(context)
