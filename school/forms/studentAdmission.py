from random import choices
from school.models.GradeClass import GradeChoices
from django import forms
from django.core.validators import RegexValidator
from django_countries.fields import CountryField
from django.db import models


class StudentRegistrationForm(forms.Form):
    CHOICES = [
        ("Christianity", "Christianity"),
        ("Islam", "Islam"),
        ("Hinduism", "Hinduism"),
        ("Buddhism", "Buddhism"),
        ("Judaism", "Judaism"),
        ("Sikhism", "Sikhism"),
        ("Other", "Other"),
    ]
    # Personal Information Section
    first_name = forms.CharField(
        max_length=100,
        required=True,
        label="First Name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "First Name"
        }),
        validators=[RegexValidator(
            regex='^[A-Za-z ]+$',
            message='Only letters and spaces are allowed'
        )]
    )

    last_name = forms.CharField(
        max_length=100,
        required=True,
        label="Last Name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Last Name"
        }),
        validators=[RegexValidator(
            regex='^[A-Za-z ]+$',
            message='Only letters and spaces are allowed'
        )]
    )

    middle_name = forms.CharField(
        max_length=100,
        required=False,
        label="Middle Name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Middle Name (optional)"
        })
    )

    date_of_birth = forms.DateField(
        required=True,
        label="Date of Birth",
        widget=forms.DateInput(attrs={
            "class": "form-control",
            "type": "date",
            "placeholder": "YYYY-MM-DD"
        })
    )

    gender = forms.ChoiceField(
        choices=[
            ("male", "Male"),
            ("female", "Female"),
            # ("other", "Other"),
            # ("prefer_not_to_say", "Prefer not to say")
        ],
        widget=forms.RadioSelect(attrs={
            "class": "icheck radio_input"
        }),
        label="Gender",
        initial="prefer_not_to_say"
    )

    # OR for a more comprehensive solution (requires django-countries):
    nationality = CountryField().formfield(
        empty_label="Select Nationality",
        widget=forms.Select(attrs={"class": "form-control"})
    )
    religion = forms.ChoiceField(choices=CHOICES, widget=forms.Select(attrs={"class": "form-control"}))
    language_spoken = forms.CharField(
        max_length=200,
        required=False,
        label="Language(s) Spoken at Home ",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Languages spoken at home"
        })
    )
    bus_stop_location = forms.CharField(
        max_length=200,
        required=False,
        label="Bus stop location",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Bus pickup point"
        })
    )

    # Academic Information Section


    previous_school = forms.CharField(
        max_length=200,
        required=False,
        label="Previous School (if any)",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Name of previous school"
        })
    )

    recent_class = forms.CharField(
        max_length=200,
        required=False,
        label="recent class completed (if any)",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Recent class  of previous school"
        })
    )


    # Medical Information Section
    medical_condition = forms.ChoiceField(
        choices=[
            ("True", "No"),
            ("False", "Yes")
        ],
        widget=forms.RadioSelect(attrs={
            "class": "icheck radio_input"
        }),
        label="Do you have any medical condition?",
        initial="no"
    )

    medical_condition_details = forms.CharField(
        max_length=500,
        required=False,
        label="Medical Condition Details",
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "placeholder": "Describe condition (if any)",
            "rows": 3
        })
    )

    physical_disability = forms.ChoiceField(
        choices=[
            ("False", "No"),
            ("True", "Yes")
        ],
        widget=forms.RadioSelect(attrs={
            "class": "icheck radio_input"
        }),
        label="Any physical disability ?",
        initial="no"
    )

    allergies = forms.CharField(
        max_length=200,
        required=False,
        label="Known Allergies",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "List any allergies"
        })
    )

    # Class and Section Information
    class_name = forms.ChoiceField(
        required=True,
        choices=GradeChoices,
        label="Entry Class",
        widget=forms.Select(attrs={
            "class": "form-control"
        }),
    )

    termly_report = forms.FileField(
        required=False,
        label="Upload  recent Termly Report",
        widget=forms.FileInput(attrs={
            "class": "form-control",
            "accept": ".pdf, .doc, .docx, .jpg, .jpeg, .png"
        }),
        )

    birt_certificate = forms.FileField(
        required=True,
        label="Upload Birth Certificate",
        widget=forms.FileInput(attrs={
            "class": "form-control",
            "accept": ".pdf, .doc, .docx, .jpg, .jpeg, .png"
        }),
    )

    nhis_card = forms.FileField(
        required=True,
        label="Upload NHIS Card",
        widget=forms.FileInput(attrs={
            "class": "form-control",
            "accept": ".pdf, .doc, .docx, .jpg, .jpeg, .png"
        }),
        help_text = "Upload a copy of the NHIS card (if applicable)"
    )

    medical_report = forms.FileField(
        required=False,
        label="Upload Medical Report (if any)",
        widget=forms.FileInput(attrs={
            "class": "form-control",
            "accept": ".pdf, .doc, .docx, .jpg, .jpeg, .png"
        }),
        help_text="Upload a recent medical report (if applicable)"
    )





    # Guardian/Emergency Contact Section
    guardian_name = forms.CharField(
        max_length=100,
        required=True,
        label="Guardian/Parent Name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Full name of guardian/parent"
        })
    )

    guardian_relationship = forms.ChoiceField(
        choices=[
            ("parent", "Parent"),
            ("sibling", "Sibling"),
            ("relative", "Relative"),
            ("guardian", "Legal Guardian"),
            ("other", "Other")
        ],
        widget=forms.Select(attrs={
            "class": "form-control"
        }),
        label="Relationship to Student",
        required=True
    )

    guardian_phone = forms.CharField(
        max_length=15,
        required=True,
        label="Guardian Phone Number",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "+233XXXXXXXXX"
        }),
        validators=[RegexValidator(
            regex='^\+?[0-9]{10,15}$',
            message='Enter a valid phone number'
        )]
    )

    guardian_email = forms.EmailField(
        required=False,
        label="Guardian Email",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Email address of guardian"
        })
    )
    guardian_address = forms.CharField(
        max_length=100,
        required=False,
        label="Address",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Guardian Address"
        })
    )

    guardian_occupation = forms.CharField(
        max_length=100,
        required=False,
        label="Occupation",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Occupation of guardian"
        })
    )

    # Emergency contact

    emergency_contact_name = forms.CharField(
        max_length=100,
        required=True,
        label="Emergency Contact Name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Full name of emergency contact"
        })
    )

    emergency_contact_phone = forms.CharField(
        max_length=15,
        required=True,
        label="Emergency Contact Phone",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "+233XXXXXXXXX"
        }),
        validators=[RegexValidator(
            regex='^\+?[0-9]{10,15}$',
            message='Enter a valid phone number'
        )]
    )
    emergency_relationship = forms.ChoiceField(
        choices=[
            ("parent", "Parent"),
            ("sibling", "Sibling"),
            ("relative", "Relative"),
            ("guardian", "Legal Guardian"),
            ("other", "Other")
        ],
        widget=forms.Select(attrs={
            "class": "form-control"
        }),
        label="Relationship to Student",
        required=True
    )

    emergency_address = forms.CharField(
        max_length=100,
        required=False,
        label="Address",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Guardian Address"
        })
    )

    # pick up information
    pick_up_person_1  = forms.CharField(
        max_length=100,
        required=True,
        label="Pick up person 1",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Full name of pick up person 1"
        })
    )
    pick_up_person_1_phone = forms.CharField(
        max_length=15,
        required=True,
        label="Pick up person 1 Phone",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "+233XXXXXXXXX"
        }),
        validators=[RegexValidator(
            regex='^\+?[0-9]{10,15}$',
            message='Enter a valid phone number'
        )]
    )

    pick_up_person_1_relationship = forms.CharField(
        max_length=100,
        required=True,
        label="Pick up person 1 Relationship",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Relationship to student"
        })
    )

    pick_up_person_2  = forms.CharField(
        max_length=100,
        required=False,
        label="Pick up person 2",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Full name of pick up person 2"
        })
    )
    pick_up_person_2_phone = forms.CharField(
        max_length=15,
        required=False,
        label="Pick up person 2 Phone",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "+233XXXXXXXXX"
        }),
        validators=[RegexValidator(
            regex='^\+?[0-9]{10,15}$',
            message='Enter a valid phone number'
        )]

    )

    pick_up_person_2_relationship = forms.CharField(
        max_length=100,
        required=False,
        label="Pick up person 2 Relationship",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Relationship to student"
        })
    )


    # Additional Information Section
    profile_photo = forms.ImageField(
        required=True,
        label="Upload Profile Photo",
        widget=forms.FileInput(attrs={
            "class": "form-control",
            "accept": "image/*"
        }),
        help_text="Upload a clear passport-sized photo (max 2MB)"
    )

    agree_to_terms = forms.BooleanField(
        required=True,
        label="I agree to the terms and conditions",
        widget=forms.CheckboxInput(attrs={
            "class": "form-check-input"
        })
    )

    def clean(self):
        cleaned_data = super().clean()

        # Medical condition validation
        medical_condition = cleaned_data.get("medical_condition")
        medical_condition_details = cleaned_data.get("medical_condition_details")

        if medical_condition == "yes" and not medical_condition_details:
            self.add_error(
                "medical_condition_details",
                "Please provide details about your medical condition."
            )

        # Profile photo size validation
        profile_photo = cleaned_data.get("profile_photo")
        if profile_photo:
            if profile_photo.size > 2 * 1024 * 1024:  # 2MB limit
                self.add_error(
                    "profile_photo",
                    "Image file too large (max 2MB)"
                )

        return cleaned_data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set required attribute for HTML5 validation
        for field_name, field in self.fields.items():
            if field.required:
                field.widget.attrs['required'] = 'required'