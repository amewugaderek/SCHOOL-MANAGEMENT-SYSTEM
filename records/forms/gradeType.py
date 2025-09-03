from django import forms
from records.models.grade import GradeType  # Cleaner import

class GradeTypeForm(forms.ModelForm):
    class Meta:
        model = GradeType
        fields = ["name", "weight"]
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter grade type name (e.g., Exam, Quiz)"
            }),
            "weight": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter weight percentage",
                "min": 0,
                "max": 100
            }),
        }
        help_texts = {
            "name": "The name of the grade category (e.g., Homework, Participation).",
            "weight": "The weight percentage this category contributes to the final grade.",
        }
        labels = {
            "name": "Grade Type Name",
            "weight": "Weight (%)",
        }