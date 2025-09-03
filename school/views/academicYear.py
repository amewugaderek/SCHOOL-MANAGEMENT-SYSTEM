from django.db import transaction, IntegrityError
from django.http import HttpResponseForbidden, Http404
from django.shortcuts import get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import redirect

from config.utils import logger
from school.forms.academicYear import AcademicYearForm
from school.models import AcademicYear
from school.models.SystemConfiguration import SystemConfiguration


class AcademicYearListView(ListView):
    model = AcademicYear
    template_name = 'system/session/academic_year.html'
    context_object_name = 'academic_years'
    redirect_url = reverse_lazy('school:academic-years')

    def get_context_data(self, **kwargs):
        """Add custom form and additional context data to the view."""
        context = super().get_context_data(**kwargs)
        edit_id = self.request.GET.get('edit')
        if edit_id:
            logger.info(f"Editing academic year with ID: {edit_id}")
            try:
                instance = get_object_or_404(AcademicYear, id=edit_id)
                context['form'] = AcademicYearForm(instance=instance)
                context['is_editing'] = True
                context['edit_academic_year'] = instance
            except Http404:
                logger.warning(f"Invalid academic year ID {edit_id} provided for editing.")
                messages.error(self.request, "Invalid academic year ID provided for editing.")
                context['form'] = AcademicYearForm()
                context['is_editing'] = False
        else:
            logger.info("Rendering empty form for creating new academic year.")
            context['form'] = AcademicYearForm()
            context['is_editing'] = False
        return context

    def post(self, request, *args, **kwargs):
        """Handle form submission for creating or updating an academic year."""
        logger.info(f"Processing POST request for academic year by user {request.user.username}")
        if request.POST.get('action') == 'delete':
            academic_year_id = request.POST.get('academic_year_id')
            logger.info(f"Delete action triggered for academic year ID: {academic_year_id}")
            try:
                academic_year = get_object_or_404(AcademicYear, id=academic_year_id)
                if academic_year.is_active:
                    logger.warning(f"Cannot delete active academic year '{academic_year}'")
                    messages.error(request, f"Cannot delete active academic year '{academic_year}'.")
                else:
                    academic_year.delete()
                    logger.info(f"Academic year '{academic_year}' deleted successfully.")
                    messages.success(request, f"Academic year '{academic_year}' deleted successfully.")
            except Http404:
                logger.warning(f"Invalid academic year ID {academic_year_id} provided.")
                messages.error(request, "Invalid academic year ID provided.")
            except Exception as e:
                logger.error(f"Error deleting academic year: {str(e)}", exc_info=True)
                messages.error(request, "An unexpected error occurred while deleting the academic year.")
            return redirect(self.redirect_url)

        edit_id = request.POST.get('edit_id')
        instance = None
        action = "created"
        if edit_id:
            logger.info(f"Update action triggered for academic year ID: {edit_id}")
            try:
                instance = AcademicYear.objects.get(id=edit_id)
                action = "updated"
            except AcademicYear.DoesNotExist:
                logger.warning(f"Invalid academic year ID {edit_id} provided.")
                messages.error(request, "Invalid academic year ID provided.")
                return redirect(self.redirect_url)

        form = AcademicYearForm(request.POST, instance=instance)
        if form.is_valid():
            try:
                with transaction.atomic():
                    academic_year = form.save()
                    logger.info(f"Academic year '{academic_year.name}' {action} successfully by user {request.user.username}")
                    messages.success(request, f"Academic year '{academic_year.name}' {action} successfully.")
                    return redirect(self.redirect_url)
            except IntegrityError as e:
                logger.error(f"Database error while {action} academic year: {str(e)}", exc_info=True)
                messages.error(request, f"A database error occurred while {action} the academic year.")
                return redirect(self.redirect_url)
            except Exception as e:
                logger.error(f"Unexpected error while {action} academic year: {str(e)}", exc_info=True)
                messages.error(request, f"An unexpected error occurred while {action} the academic year.")
                return redirect(self.redirect_url)
        else:
            logger.warning(f"Form validation failed: {form.errors.as_json()}")
            messages.error(request, "Error creating academic year. Please correct the errors below.")
            self.object_list = self.get_queryset()
            context = self.get_context_data(form=form)
            if edit_id and instance:
                context['is_editing'] = True
                context['edit_academic_year'] = instance
            return self.render_to_response(context)

    def get(self, request, *args, **kwargs):
        """Override GET to log access and handle errors."""
        logger.info(f"User {request.user.username} accessed AcademicYearListView")
        try:
            return super().get(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Error rendering academic year list for user {request.user.username}: {str(e)}", exc_info=True)
            messages.error(request, "An error occurred while loading the academic year list.")
            return redirect(self.redirect_url)


class SessionCreateView(CreateView):
    model = AcademicYear
    # fields = ['name', 'start_date', 'end_date', 'is_active']
    template_name = 'system/session/session_form.html'
    success_url = reverse_lazy('session-list')

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.object.is_active:
            # Update system config if activated
            config = SystemConfiguration.get_solo()
            config.current_session = self.object
            config.save()
        return response



def activate_session(request, pk):
    if not request.user.is_staff:
        return HttpResponseForbidden()

    session = get_object_or_404(AcademicYear, pk=pk)
    session.activate()
    messages.success(request, f"'{session.name}' is now the active session")
    return redirect('session-list')