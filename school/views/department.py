import json

from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction, IntegrityError
from django.http import JsonResponse, HttpResponseBadRequest, Http404
from django.shortcuts import get_object_or_404, render, redirect
from django.template.loader import render_to_string
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy

from config.utils import logger
from school.forms.department import DepartmentForm
from school.models.Department import Department


class DepartmentListView(ListView):
    model = Department
    template_name = 'system/department/list.html'
    context_object_name = 'departments'
    # filterset_class = DepartmentFilter
    paginate_by = 10
    permission_required = 'school.view_department'
    redirect_url = reverse_lazy('school:department-list')

    def get_queryset(self):
        return Department.objects.all().order_by('name')
    def get_context_data(self, **kwargs):
        """Add custom form and additional context data to the view."""
        context = super().get_context_data(**kwargs)
        edit_id = self.request.GET.get('edit')
        if edit_id:
            logger.info(f"User {self.request.user.username} editing department with ID: {edit_id}")
            try:
                instance = get_object_or_404(Department, id=edit_id)
                context['form'] = DepartmentForm(instance=instance)
                context['is_editing'] = True
                context['edit_department'] = instance
            except Http404:
                logger.warning(f"Invalid department ID {edit_id} provided for editing by user {self.request.user.username}")
                messages.error(self.request, "Invalid department ID provided for editing.")
                context['form'] = DepartmentForm()
                context['is_editing'] = False
        else:
            logger.info(f"User {self.request.user.username} rendering empty form for creating new department")
            context['form'] = DepartmentForm()
            context['is_editing'] = False
        return context

    def post(self, request, *args, **kwargs):
        """Handle form submission for creating, updating, or deleting a department."""
        logger.info(f"Processing POST request for department by user {request.user.username}")
        if request.POST.get('action') == 'delete':
            department_id = request.POST.get('department_id')
            logger.info(f"Delete action triggered for department ID: {department_id} by user {request.user.username}")
            try:
                department = get_object_or_404(Department, id=department_id)
                # Adjust deletion checks as needed (e.g., check related objects)
                department.delete()
                logger.info(f"Department '{department.name}' deleted successfully by user {request.user.username}")
                messages.success(request, f"Department '{department.name}' deleted successfully.", extra_tags="success")
            except Http404:
                logger.warning(f"Invalid department ID {department_id} provided by user {request.user.username}")
                messages.error(request, "Invalid department ID provided.")
            except Exception as e:
                logger.error(f"Error deleting department ID {department_id}: {str(e)}", exc_info=True)
                messages.error(request, "An unexpected error occurred while deleting the department.")
            return redirect(self.redirect_url)

        # Handle form submission for creating or updating a department
        edit_id = request.POST.get('edit_id')
        instance = None
        action = "created"
        if edit_id:
            logger.info(f"Update action triggered for department ID: {edit_id} by user {request.user.username}")
            try:
                instance = get_object_or_404(Department, id=edit_id)
                action = "updated"
            except Http404:
                logger.warning(f"Invalid department ID {edit_id} provided by user {request.user.username}")
                messages.error(request, "Invalid department ID provided.")
                return redirect(self.redirect_url)

        form = DepartmentForm(request.POST, instance=instance)
        if form.is_valid():
            try:
                with transaction.atomic():
                    department = form.save()
                    logger.info(f"Department '{department.name}' {action} successfully by user {request.user.username}")
                    messages.success(request, f"Department '{department.name}' {action} successfully.", extra_tags="success")
                    return redirect(self.redirect_url)
            except IntegrityError as e:
                logger.error(f"Database error while {action} department: {str(e)}", exc_info=True)
                messages.error(request, f"A database error occurred while {action} the department.", extra_tags="danger")
                return redirect(self.redirect_url)
            except Exception as e:
                logger.error(f"Unexpected error while {action} department: {str(e)}", exc_info=True)
                messages.error(request, f"An unexpected error occurred while {action} the department.", extra_tags="danger")
                return redirect(self.redirect_url)
        else:
            logger.warning(f"Form validation failed while trying to {action} a department by user {request.user.username}. Errors: {form.errors.as_text()}")
            messages.error(request, f"Error {action} department. Please correct the errors below.", extra_tags="danger")
            self.object_list = self.get_queryset()
            context = self.get_context_data(form=form)
            if edit_id and instance:
                context['is_editing'] = True
                context['edit_department'] = instance
            return self.render_to_response(context)

    def get(self, request, *args, **kwargs):
        """Override GET to log access and handle errors."""
        logger.info(f"User {self.request.user.username} accessed DepartmentListView")
        try:
            return super().get(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Error rendering department list for user {request.user.username}: {str(e)}", exc_info=True)
            messages.error(request, "An error occurred while loading the department list.", extra_tags="danger")
            return redirect(self.redirect_url)




class DepartmentCreateView(CreateView):
    model = Department
    form_class = DepartmentForm
    template_name = "system/department/create.html"  # Make sure this template exists
    success_url = "school:department-list"  # Redirect to department list after creation

    def get_context_data(self, **kwargs):
        """Add custom context data."""
        context = super().get_context_data(**kwargs)
        context["active_icon"] = ["settings", "block"]
        return context


    def form_valid(self, form):
        """Perform actions before saving the new department."""
        action = self.request.POST.get('action', 'save')

        try:
            department = form.save()
            # Handle action-specific redirection
            if action == "save_and_add":
                messages.success(
                    self.request,
                    f"Block '{department.name}' created successfully! You can add another one.",
                    extra_tags="success"
                )
                return self.render_to_response(self.get_context_data(form=self.form_class()))
            else:
                messages.success(
                    self.request,
                    f"{department.name}' added successfully!",
                    extra_tags="success",
                )

            return super().form_valid(form)
        except Exception as e:
            logger.error("Error creating Department", exc_info=e)
            messages.error(
                self.request,
                "There was an error during Block creation!",
                extra_tags="danger"
            )
            return self.form_invalid(form)

    def form_invalid(self, form):
        """Handle an invalid form submission."""
        messages.error(self.request, "Please correct the errors and try again.", extra_tags="danger")
        return super().form_invalid(form)

class DepartmentUpdateView(UpdateView):
    model = Department
    form_class = DepartmentForm
    template_name = "system/department/update.html"
    success_url = reverse_lazy("school:department-list")  # Correct way

    def get_context_data(self, **kwargs):
        """Add custom context data."""
        context = super().get_context_data(**kwargs)
        context["active_icon"] = ["settings", "block"]
        return context

    def form_valid(self, form):
        """Perform actions before saving the updated department."""
        response = super().form_valid(form)  # Let Django handle saving
        department = self.object  # Updated department instance

        messages.success(
            self.request,
            f"{department.name} updated successfully!",
            extra_tags="success",
        )

        return response  # Redirect to success_url

    def form_invalid(self, form):
        """Handle an invalid form submission."""
        messages.error(
            self.request,
            "Please correct the errors and try again.",
            extra_tags="danger",
        )
        return super().form_invalid(form)


def department_delete(request, pk):
    """
    Deletes a department by its primary key (ID).

    Args:
        request (HttpRequest): The HTTP request object.
        pk (int): The primary key (ID) of the department to be deleted.

    Returns:
        HttpResponseRedirect: Redirects to the department list with success or error messages.
    """
    department = get_object_or_404(Department, pk=pk)  # Ensure it uses pk

    try:
        department_name = department.name  # Store name before deletion
        department.delete()
        messages.success(request, f'Department "{department_name}" deleted successfully!', extra_tags="success")
        logger.info(f"Department '{department_name}' (ID: {pk}) deleted successfully by {request.user}")
    except Exception as e:
        logger.error(f"Error deleting department '{department.name}' (ID: {pk}): {e}", exc_info=True)
        messages.error(request, "An error occurred while deleting the department. Please try again.", extra_tags="danger")
        return redirect(request.META.get("HTTP_REFERER") or reverse("school:department-list"))  # Safe fallback

    return redirect("school:department-list")