from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth.models import User
# from django_recaptcha import widgets
# from django_recaptcha.fields import ReCaptchaField
from django.contrib.auth import password_validation
from django.contrib.auth.forms import SetPasswordForm


class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Username or email',
                "class": "form-control border-primary"
            }
        ))
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'placeholder': 'Password',
                "class": "form-control border-primary"
            }
        ))

class CustomPasswordChangeForm(PasswordChangeForm):
    class Meta:
        model = get_user_model()
        fields = ['old_password', 'new_password1', 'new_password2']

    def clean_new_password1(self):
        new_password = self.cleaned_data.get('new_password1')

        # Custom password validation (you can adjust the logic here)
        if len(new_password) < 8:
            raise forms.ValidationError("Password must be at least 8 characters long.")

        if new_password.isdigit():
            raise forms.ValidationError("Password cannot be entirely numeric.")

        # Add other custom checks if necessary

        return new_password
    
class FirstTimePasswordChangeForm(SetPasswordForm):
    """
    A form that lets a user change their password without entering the old password
    """
    def __init__(self, user, *args, **kwargs):
        super().__init__(user, *args, **kwargs)
        self.fields.pop('old_password', None)  

    def clean(self):
        password1 = self.cleaned_data.get('new_password1')
        password2 = self.cleaned_data.get('new_password2')
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("The two password fields didn't match.")
        
                # Custom password validation (you can adjust the logic here)
        if len(password1) < 8:
            raise forms.ValidationError("Password must be at least 8 characters long.")

        if password1.isdigit():
            raise forms.ValidationError("Password cannot be entirely numeric.")

        password_validation.validate_password(password1, self.user)
        return self.cleaned_data


class StaffProfileForm(forms.ModelForm):
    # User fields
    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        disabled=True,  # Email shouldn't be changed casually
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    class Meta:
        # model = StaffProfile
        fields = [
            'title', 'suffix', 'phone', 
            'role', 'is_active'
        ]
        widgets = {
            'title': forms.Select(attrs={'class': 'form-select'}),
            'suffix': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        staff = super().save(commit=False)
        if commit:
            # Update user fields
            user = staff.user
            user.first_name = self.cleaned_data['first_name']
            user.last_name = self.cleaned_data['last_name']
            user.save()
            staff.save()
        return staff