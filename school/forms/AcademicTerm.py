# school/forms.py
from django import forms
from school.models import AcademicTerm, AcademicYear

class AcademicTermForm(forms.ModelForm):
    academic_year = forms.ModelChoiceField(
        queryset=AcademicYear.objects.filter(is_active=True),
        widget=forms.Select(attrs={"class": "form-control"}),
        label="Academic Year"
    )

    class Meta:
        model = AcademicTerm
        fields = ["academic_year", "name", "start_date", "end_date", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Term 1"}),
            "start_date": forms.DateInput(attrs={"class": "form-control", "type": "date", "required": "required"}),
            "end_date": forms.DateInput(attrs={"class": "form-control", "type": "date", "required": "required"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "name": "Term Name",
            "start_date": "Start Date",
            "end_date": "End Date",
            "is_active": "Set as Active",
        }
        help_texts = {
            "is_active": "Only one term can be active per academic year.",
        }
        

    # def clean(self):
    #     cleaned_data = super().clean()
    #     start_date = cleaned_data.get("start_date")
    #     end_date = cleaned_data.get("end_date")
    #     session = cleaned_data.get("session")
    #
    #     if start_date and end_date:
    #         if end_date <= start_date:
    #             raise forms.ValidationError("End date must be after start date.")
    #         if session:
    #             if start_date < session.start_date or end_date > session.end_date:
    #                 raise forms.ValidationError("Term dates must fall within the academic year's dates.")
    #     return cleaned_data