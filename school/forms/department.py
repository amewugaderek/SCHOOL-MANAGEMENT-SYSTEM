from django import forms
from authentication.models import User
from school.models.Department import Department  # Corrected import

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'head', 'description', 'department_icon']  # Fixed 'Head' → 'head'
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Department Name'}),
            'head': forms.Select(attrs={'class': 'form-control'}),  # HOD Dropdown
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description'}),
            'department_icon': forms.FileInput(attrs={'class': 'form-control'}),
        }


    def __init__(self, *args, **kwargs):
        """Limit HOD choices to staff members within the selected school."""
        super().__init__(*args, **kwargs)
        # Limit HOD choices to staff members with is_teacher=True
        self.fields['head'].queryset = User.objects.filter(user_type="TEACHING")
        self.fields['head'].required = False

    def clean_description(self):
        """Ensure the description is meaningful and not just spaces."""
        description = self.cleaned_data.get('description', "").strip()
        if len(description) < 10:
            raise forms.ValidationError("Description must be at least 10 characters long.")
        return description


