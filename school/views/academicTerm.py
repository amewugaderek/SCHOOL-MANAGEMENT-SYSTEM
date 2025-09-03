# school/views.py
import logging
from django.views.generic import ListView
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction

from school.forms.AcademicTerm import AcademicTermForm
from school.models import AcademicTerm, AcademicYear, SystemConfiguration
from school.models.SystemConfiguration import SystemConfiguration
logger = logging.getLogger(__name__)

class AcademicTermListView(ListView):
    model = AcademicTerm
    template_name = 'system/term/term_list.html'
    context_object_name = 'academic_terms'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Term Form
        edit_id = self.request.GET.get('edit')
        if edit_id:
            instance = get_object_or_404(AcademicTerm, id=edit_id)
            context['form'] = AcademicTermForm(instance=instance)
            context['is_editing'] = True
            context['edit_term'] = instance
        else:
            context['form'] = AcademicTermForm()
            context['is_editing'] = False

        context['active_year'] = AcademicYear.objects.filter(is_active=True).first()
        # context['config'] = SystemConfiguration.get_or_create()
        return context

    def post(self, request, *args, **kwargs):
        edit_id = request.POST.get('edit_id')
        if edit_id:
            instance = get_object_or_404(AcademicTerm, id=edit_id)
            form = AcademicTermForm(request.POST, instance=instance)
            action = "updated"
        else:
            form = AcademicTermForm(request.POST)
            action = "created"

        if form.is_valid():
            try:
                with transaction.atomic():
                    term = form.save()
                    logger.info(f"Academic term '{term.name}' {action} successfully by user {request.user.username}")
                    messages.success(request, f"Academic term '{term.name}' {action} successfully.")
                    return redirect('school:academic-terms')
            except Exception as e:
                logger.error(f"Error {action} academic term: {str(e)}", exc_info=True)
                messages.error(request, f"An unexpected error occurred while {action} the academic term.")
                return redirect('school:academic-terms')

        else:
            logger.warning(f"Form validation failed for {action}: {form.errors.as_json()}")
            messages.error(request, f"Error {action} academic term. Please correct the errors below.")
            self.object_list = self.get_queryset()
            context = self.get_context_data(form=form, is_editing=bool(edit_id), edit_term=instance if edit_id else None)
            return self.render_to_response(context)

def activate_academic_term(request, term_id):
    if request.method == "POST":
        config = SystemConfiguration.load()
        term = get_object_or_404(AcademicTerm, id=term_id)
        term.activate()
        config.current_term = term
        config.current_session = term.academic_year
        config.save()
        messages.success(request, f"{term.name} in {term.academic_year.name} is now the active term.")
    return redirect('school:academic-terms')