from django.db import transaction, IntegrityError
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView
from django.contrib import messages
from config.utils import logger
from school.forms.subject import SubjectForm
from school.models.Department import Department
from school.models.Subject import Subject
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse_lazy


class SubjectListView(ListView):
    model = Subject
    template_name = 'system/subject/list.html'
    context_object_name = 'subjects'
    # filterset_class = SubjectFilter
    paginate_by = 10
    redirect_url = reverse_lazy('school:subject-list')

    def get_context_data(self, **kwargs):
        """Add custom form and additional context data to the view."""
        context = super().get_context_data(**kwargs)
        context['active_icon'] = ['settings', 'block']
        edit_id = self.request.GET.get('edit')
        if edit_id:
            logger.info(f"User {self.request.user.username} editing subject with ID: {edit_id}")
            try:
                instance = get_object_or_404(Subject, id=edit_id)
                context['form'] = SubjectForm(instance=instance)
                context['is_editing'] = True
                context['edit_subject'] = instance
            except Http404:
                logger.warning(f"Invalid subject ID {edit_id} provided for editing by user {self.request.user.username}")
                messages.error(self.request, "Invalid subject ID provided for editing.")
                context['form'] = SubjectForm()
                context['is_editing'] = False
        else:
            logger.info(f"User {self.request.user.username} rendering empty form for creating new subject")
            context['form'] = SubjectForm()
            context['is_editing'] = False
        return context

    def post(self, request, *args, **kwargs):
        """Handle form submission for creating, updating, or deleting a subject."""
        logger.info(f"Processing POST request for subject by user {request.user.username}")
        if request.POST.get('action') == 'delete':
            subject_id = request.POST.get('subject_id')
            logger.info(f"Delete action triggered for subject ID: {subject_id} by user {request.user.username}")
            try:
                subject = get_object_or_404(Subject, id=subject_id)
                # Adjust deletion checks as needed (e.g., check related objects)
                subject.delete()
                logger.info(f"Subject '{subject.name}' deleted successfully by user {request.user.username}")
                messages.success(request, f"Subject '{subject.name}' deleted successfully.", extra_tags="success")
            except Http404:
                logger.warning(f"Invalid subject ID {subject_id} provided by user {request.user.username}")
                messages.error(request, "Invalid subject ID provided.")
            except Exception as e:
                logger.error(f"Error deleting subject ID {subject_id}: {str(e)}", exc_info=True)
                messages.error(request, "An unexpected error occurred while deleting the subject.")
            return redirect(self.redirect_url)

        # Handle form submission for creating or updating a subject
        edit_id = request.POST.get('edit_id')
        instance = None
        action = "created"
        if edit_id:
            logger.info(f"Update action triggered for subject ID: {edit_id} by user {request.user.username}")
            try:
                instance = get_object_or_404(Subject, id=edit_id)
                action = "updated"
            except Http404:
                logger.warning(f"Invalid subject ID {edit_id} provided by user {request.user.username}")
                messages.error(request, "Invalid subject ID provided.")
                return redirect(self.redirect_url)

        form = SubjectForm(request.POST, instance=instance)
        if form.is_valid():
            try:
                with transaction.atomic():
                    subject = form.save()
                    logger.info(f"Subject '{subject.name}' {action} successfully by user {request.user.username}")
                    messages.success(request, f"Subject '{subject.name}' {action} successfully.", extra_tags="success")
                    return redirect(self.redirect_url)
            except IntegrityError as e:
                logger.error(f"Database error while {action} subject: {str(e)}", exc_info=True)
                messages.error(request, f"A database error occurred while {action} the subject.", extra_tags="danger")
                return redirect(self.redirect_url)
            except Exception as e:
                logger.error(f"Unexpected error while {action} subject: {str(e)}", exc_info=True)
                messages.error(request, f"An unexpected error occurred while {action} the subject.", extra_tags="danger")
                return redirect(self.redirect_url)
        else:
            logger.warning(f"Form validation failed while trying to {action} a subject by user {request.user.username}. Errors: {form.errors.as_text()}")
            messages.error(request, f"Error {action} subject. Please correct the errors below.", extra_tags="danger")
            self.object_list = self.get_queryset()
            context = self.get_context_data(form=form)
            if edit_id and instance:
                context['is_editing'] = True
                context['edit_subject'] = instance
            return self.render_to_response(context)

    def get(self, request, *args, **kwargs):
        """Override GET to log access and handle errors."""
        logger.info(f"User {request.user.username} accessed SubjectListView")
        try:
            return super().get(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Error rendering subject list for user {request.user.username}: {str(e)}", exc_info=True)
            messages.error(request, "An error occurred while loading the subject list.", extra_tags="danger")
            return redirect(self.redirect_url)


def subject_delete(request, pk):
    """
    Deletes a Subject by its primary key (ID).

    Args:
        request (HttpRequest): The HTTP request object.
        pk (int): The primary key (ID) of the subject to be deleted.

    Returns:
        HttpResponseRedirect: Redirects to the subject list with success or error messages.
    """
    subject = get_object_or_404(Subject, pk=pk)  # Ensure it uses pk

    try:
        subject_name = subject.name  # Store name before deletion
        subject.delete()
        messages.success(request, f'Subject "{subject_name}" deleted successfully!', extra_tags="success")
        logger.info(f"Subject '{subject_name}' (ID: {pk}) deleted successfully by {request.user}")
    except Exception as e:
        logger.error(f"Error deleting subject '{subject.name}' (ID: {pk}): {e}", exc_info=True)
        print('Error: ',e)
        messages.error(request, "An error occurred while deleting the subject. Please try again.", extra_tags="danger")
        return redirect(request.META.get("HTTP_REFERER", "school:subject-list"))  # Redirect to previous page if error

    return redirect("school:subject-list") 