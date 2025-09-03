from django.shortcuts import render, redirect
from django import forms
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth.models import User
from django.views.generic import View
from django.contrib import messages
from authentication.forms import LoginForm, CustomPasswordChangeForm,FirstTimePasswordChangeForm
from config.utils import logger
from django.urls import reverse_lazy, reverse
from django.contrib.auth.views import PasswordChangeView

# Create your views here.

class LoginView(View):
    """
    Handles staff login with two-step verification (OTP).
    """
    def get(self, request):
        """
        Display the login form.
        """
        logger.debug("Rendering login form.")
        form = LoginForm()
        return render(request, "auth/login.html", {"form": form})

    def post(self, request):
        """
        Handles POST requests to process user login.
        """
        logger.debug("Processing login form.")
        form = LoginForm(request.POST)

        if not form.is_valid():
            messages.error(request, "Invalid form submission. Please check your input.", extra_tags="danger")
            return render(request, "auth/login.html", {"form": form})

        username = form.cleaned_data.get("username")
        password = form.cleaned_data.get("password")

        logger.debug(f"Attempting to authenticate user {username}.")
        user = authenticate(request=request, username=username, password=password)

        if user is None or not user.is_active:
            messages.error(request, "Invalid username or password.", extra_tags="danger")
            return render(request, "auth/login.html", {"form": form})

        # Log the user in
        login(request, user)
        logger.debug(f"Authenticated user {username}.")

        # Store user and staff details in the session safely
        request.session["user_id"] = user.id
        request.session["school"] = getattr(user, "school_id", None)
        request.session["user_type"] = getattr(user, "user_type", None)
        request.session["role"] = getattr(user, "role", None)
        logger.debug(f"User {username} logged in successfully. Redirecting based on role.")
        
        # Redirect based on role
        role_url_map = {
            "HEAD_MASTER": "school:index",
            "CLASS_TEACHER": "school:class-teacher-dashboard",
            "SUBJECT_TEACHER": "school:subject-teacher-dashboard",
        }
        print(user.role)
        return redirect(reverse(role_url_map.get(user.role, "school:index")))

  

class LogoutView(View):
    """
    View for handling user logout.

    Logs the user out, clears session data, and redirects to the login page.
    """

    def get(self, request):
        """
        Handles GET requests to log the user out.

        Clears session data, displays a goodbye message, and redirects to the login page.

        Returns:
            Redirect to the login page.
        """
        user = request.user
        request.session.flush()

        messages.success(request, f'Goodbye')

        logout(request)
        return redirect('default:login')

class CustomPasswordChangeView(PasswordChangeView):
    form_class = CustomPasswordChangeForm
    template_name = 'backend/accounts/password_change.html'
    success_url = reverse_lazy('authentication:profile')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Password changed successfully.", extra_tags='success')  #
        return response


class FirstPasswordChangeView(PasswordChangeView):
    """
    View to force first-time password change for staff users.
    """
    form_class = FirstTimePasswordChangeForm
    template_name = 'backend/accounts/first_time.html'
    success_url = reverse_lazy('authentication:profile')

    def form_valid(self, form):
        """Update force_password_change and save the new password."""
        user = self.request.user
        try:
            if hasattr(user, 'staff') and getattr(user.staff, 'force_password_change', False):
                user.staff.force_password_change = False
                user.staff.save(update_fields=['force_password_change'])
                logger.info(f"Password changed for user {user.email}, force_password_change reset.")
        except Exception as e:
            logger.error(f"Error updating force_password_change for user {user.email}: {str(e)}")
            messages.error(self.request, "Error saving password change. Please try again.", extra_tags='danger')
            return self.form_invalid(form)

        messages.success(
            self.request,
            "Your password has been changed successfully. You can now access your dashboard.",
            extra_tags='success'
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """Log form errors and display to user."""
        logger.warning(f"Password change failed for user {self.request.user.email}: {form.errors}")
        messages.error(
            self.request,
            "Please correct the errors below to change your password.",
            extra_tags='danger'
        )
        return super().form_invalid(form)

