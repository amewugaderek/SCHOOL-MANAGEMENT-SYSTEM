from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from typing import Any, Dict
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.generic import UpdateView, DetailView

from django.core.exceptions import ObjectDoesNotExist
from authentication.forms import StaffProfileForm
from authentication.models import User
from config.utils import  logger
from django.http import Http404, HttpRequest, HttpResponse


class UserProfileView(DetailView):
    """
    Displays the profile of the logged-in staff member with proper validation.
    """
    model = User
    template_name = 'backend/accounts/profile.html'
    context_object_name = 'staff_profile'
    login_url = reverse_lazy("authentication:login")

    def get_object(self, queryset=None) -> User:
        """
        Retrieve the User for the logged-in user with related user data.
        Raises 404 if profile doesn't exist.
        """
        queryset = User.objects.select_related('user')
        try:
            return queryset.get(user=self.request.user)
        except User.DoesNotExist:
            logger.error(
                "Staff profile missing for user %s (%s)",
                self.request.user.pk,
                self.request.user.email
            )
            raise Http404("Your staff profile was not found. Please contact support.")

    def get_context_data(self, **kwargs: Any) -> Dict[str, Any]:
        """Enhance template context with additional data"""
        context = super().get_context_data(**kwargs)
        
        return context



class EditProfileView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = StaffProfileForm
    template_name = 'backend/staff_form.html'
    success_url = reverse_lazy('authentication:user_profile')
    login_url = reverse_lazy("authentication:login")

    def get_object(self, queryset=None):
        """Get the staff profile for current user"""
        try:
            return User.objects.select_related('user').get(user=self.request.user)
        except User.DoesNotExist:
            messages.error(self.request, "Staff profile not found")
            return None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
       
        return context

    def form_valid(self, form):
        messages.success(self.request, "Profile updated successfully")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Please correct the errors below")
        return super().form_invalid(form)


