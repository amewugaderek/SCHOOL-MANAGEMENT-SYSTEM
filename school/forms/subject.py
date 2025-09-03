from django import forms
from school.models.Subject import Subject
from django.db.models import Q

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["name", "department", "description", "subject_type", "book_cover"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter subject name"}),
            "department": forms.Select(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Brief description"}),
            "subject_type": forms.Select(attrs={"class": "form-control"}),
            "book_cover": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def clean_name(self):
        """Ensure unique subject names per department."""
        name = self.cleaned_data.get("name")
        department = self.cleaned_data.get("department")
        subject_type = self.cleaned_data.get("subject_type")

        if Subject.objects.filter(Q(name=name), Q(department=department), Q(subject_type=subject_type)).exists():
            raise forms.ValidationError("A subject with this name already exists in this department.")

        return name
