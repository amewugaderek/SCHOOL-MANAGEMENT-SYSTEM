from django import forms
from account.models.Staff import EducationalBackground, StaffEmergencyContact
from authentication.models import User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class StaffProfileForm(forms.ModelForm):

    # Educational Background Fields
    level_of_education = forms.ChoiceField(
        choices=EducationalBackground.LEVEL_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select select2'})
    )
    qualification_type = forms.ChoiceField(
        choices=EducationalBackground.QUALIFICATION_TYPE,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select select2'})
    )
    institution = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('Institution Name')})
    )
    year_completed = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control', 'type': 'date'}),
        required=False
    )
    training_courses = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2})
    )
    major_specialization = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2})
    )

    # Emergency Contact Fields
    emergency_contact_name = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Full Name'})
    )
    emergency_contact_phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Phone Number'})
    )
    emergency_contact_alternate_phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Phone Number'})
    )
    emergency_contact_relationship = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Relationship'})
    )
    emergency_email = forms.EmailField(
        max_length=100,
        required=False,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email'})
    )
    emergency_address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2, 'placeholder': 'Address'})
    )

    class Meta:
        model = User
        fields = [
            # Personal Information
            'first_name', 'middle_name', 'last_name',
            'date_of_birth', 'gender', 'marital_status',
            'profile_pic', 'blood_group', 'known_allergies',

            # Professional Information
            'role',

            # Contact Information
            'email', 'phone', 'address',

            # Notes
            'notes', 'user_type'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'date_of_birth': forms.DateInput({'class': 'form-control', 'type': 'date'}),
            'blood_group': forms.TextInput({'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={
                'type': "tel",
                'class': 'form-control'}),
            
            'gender': forms.Select(attrs={'class': 'form-select select2'}),
            'marital_status': forms.Select(attrs={'class': 'form-select select2'}),
            'user_type': forms.Select(attrs={'class': 'form-select select2'}),
            'role': forms.Select(attrs={'class': 'form-select select2'}),
            'address': forms.Textarea(attrs={'rows': 3}),
            'known_allergies': forms.Textarea(attrs={'class': 'form-control','rows': 2}),
            'notes': forms.Textarea(attrs={'class': 'form-control','rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Load existing related data if available
        if self.instance.pk:
            # Get first educational background if exists
            educations = self.instance.educational_backgrounds.first()
            if educations:
                self.fields['level_of_education'].initial = educations.level_of_education
                self.fields['qualification_type'].initial = educations.qualification_type
                self.fields['institution'].initial = educations.institution
                self.fields['year_completed'].initial = educations.year_completed
                self.fields['training_courses'].initial = educations.training_courses
                self.fields['major_specialization'].initial = educations.major_specialization

            # Get primary emergency contact if exists
            emergency_contact = self.instance.emergency_contacts.filter(
                is_primary=True).first()
            if emergency_contact:
                self.fields['emergency_contact_name'].initial = emergency_contact.full_name
                self.fields['emergency_contact_phone'].initial = emergency_contact.phone_number
                self.fields['emergency_contact_alternate_phone'].initial = emergency_contact.alternative_phone
                self.fields['emergency_contact_relationship'].initial = emergency_contact.relationship
                self.fields['emergency_email'].initial = emergency_contact.email
                self.fields['emergency_address'].initial = emergency_contact.address

    def save(self, commit=True):
        user = super().save(commit=commit)

        if commit:
            # Save educational background
            if any(self.cleaned_data.get(field) for field in ['level_of_education', 'institution', 'year_completed']):
                education = user.educational_backgrounds.first()
                if not education:
                    education = EducationalBackground(user=user)

                education.level_of_education = self.cleaned_data.get(
                    'level_of_education')
                education.qualification_type = self.cleaned_data.get(
                    'qualification_type')
                education.institution = self.cleaned_data.get('institution')
                education.year_completed = self.cleaned_data.get(
                    'year_completed')
                education.training_courses = self.cleaned_data.get(
                    'training_courses')
                education.major_specialization = self.cleaned_data.get(
                    'major_specialization')
                education.save()

            # Save emergency contact (primary)
            if any(self.cleaned_data.get(field) for field in [
                'emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship',
                'emergency_contact_alternate_phone', 'emergency_email', 'emergency_address'
            ]):
                contact = user.emergency_contacts.filter(is_primary=True).first()
                if not contact:
                    contact = StaffEmergencyContact(user=user, is_primary=True)

                contact.full_name = self.cleaned_data.get('emergency_contact_name')
                contact.phone_number = self.cleaned_data.get('emergency_contact_phone')
                contact.alternative_phone = self.cleaned_data.get('emergency_contact_alternate_phone')
                contact.relationship = self.cleaned_data.get('emergency_contact_relationship')
                contact.email = self.cleaned_data.get('emergency_email')
                contact.address = self.cleaned_data.get('emergency_address')
                contact.is_primary = True
                contact.save()

        return user

    def clean_emergency_contact_phone(self):
        phone = self.cleaned_data.get('emergency_contact_phone')
        if phone and not phone.isdigit():
            raise ValidationError(
                _("Phone number should contain only digits."))
        return phone
