from django import forms
from school.models import AcademicYear


class AcademicYearForm(forms.ModelForm):
    class Meta:
        model = AcademicYear
        fields = ["name", "start_date", "end_date", "structure", "is_active"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter year name (e.g., 2024/2025)",
                    "maxlength": "20",  # Matches model's max_length
                }
            ),
            "start_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                    "required": "required",
                }
            ),
            "end_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                    "required": "required",
                }
            ),
            "structure": forms.Select(
                attrs={"class": "form-control"}
            ),
            "is_active": forms.CheckboxInput(
                attrs={"class": "form-check-input"}
            ),
        }
        labels = {
            "name": "Academic Year Name",
            "start_date": "Start Date",
            "end_date": "End Date",
            "structure": "Term Structure",
            "is_active": "Set as Active",
        }
        help_texts = {
            "structure": "Choose whether this year uses three terms or two semesters. Terms will be auto-created upon saving.",
            "is_active": "Only one academic year can be active at a time.",
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        # Validate date order
        if start_date and end_date:
            if end_date <= start_date:
                raise forms.ValidationError("End date must be after start date.")

        # Validate minimum duration based on structure
        structure = cleaned_data.get("structure")
        if start_date and end_date and structure:
            from datetime import timedelta
            min_days = 180 if structure == "semesters" else 270  # Rough estimate: 6 months vs. 9 months
            if (end_date - start_date).days < min_days:
                raise forms.ValidationError(
                    f"The academic year must span at least {min_days} days for {structure}."
                )

        return cleaned_data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add dynamic help text for new instances
        if not self.instance.pk:
            self.fields["name"].help_text = "After saving, terms or semesters will be auto-generated."