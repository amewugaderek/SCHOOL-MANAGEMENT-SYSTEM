from django import forms
from school.models.Subject import Subject
from school.models.GradeClass import GradeClass

class GradeClassForm(forms.ModelForm):
    subject = forms.ModelMultipleChoiceField(
            queryset=Subject.objects.all(),  # Ensure it gets all available subjects
            widget=forms.CheckboxSelectMultiple(),
            required=False,  # If the subject is optional
        )

    class Meta:
        model = GradeClass
        fields = ["class_name", "grade", "class_teacher"]
        widgets = {
            "class_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter class name"}),
            "grade": forms.Select(attrs={"class": "form-control"}),
            "class_teacher": forms.Select(attrs={"class": "form-control"}),
        }

