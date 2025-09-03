from django import forms
from financial.models import FeeType  # Cleaner import

class FeeTypeForm(forms.ModelForm):


    class Meta:
        model = FeeType
        fields = ["name", "description", "is_recurring"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter fee type name"},),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Enter description"}),
            "is_recurring": forms.CheckboxInput(attrs={"class": "icheck radio_input"})
        }

        help_texts = {
            "name": "This is the name of the fee (e.g., Tuition, Library Fee).",
            "description": "Give a brief description of what this fee covers.",
            "is_recurring": "Check if this fee is charged repeatedly (e.g., monthly, yearly)."
        }

        labels = {
            "name": "Fee Type Name",
            "description": "Description",
            "is_recurring": "Is Recurring?",
        }
