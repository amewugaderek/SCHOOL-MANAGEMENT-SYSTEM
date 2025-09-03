from django import forms
from records.models.grade import GradeScale


class GradeScaleForm(forms.ModelForm):
    class Meta:
        model = GradeScale
        fields = ["letter", "min_percentage", "max_percentage"]
        widgets = {
            "letter": forms.Select(attrs={
                "class": "form-control"
            }),
            "min_percentage": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 0,
                "max": 100
            }),
            "max_percentage": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 0,
                "max": 100
            }),
        }
        help_texts = {
            "letter": "The letter grade designation.",
            "min_percentage": "The minimum percentage required for this grade.",
            "max_percentage": "The maximum percentage for this grade.",
        }
        labels = {
            "letter": "Letter Grade",
            "min_percentage": "Minimum %",
            "max_percentage": "Maximum %",
        }

    def clean(self):
        cleaned_data = super().clean()
        min_percentage = cleaned_data.get("min_percentage")
        max_percentage = cleaned_data.get("max_percentage")

        if min_percentage and max_percentage:
            if min_percentage >= max_percentage:
                raise forms.ValidationError(
                    "Minimum percentage must be less than maximum percentage."
                )
            if min_percentage < 0 or max_percentage > 100:
                raise forms.ValidationError(
                    "Percentages must be between 0 and 100."
                )

        return cleaned_data
