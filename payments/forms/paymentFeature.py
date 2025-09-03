from django import forms
from django.db.models import Q
from payments.models import PaymentFeature

class PaymentFeatureForm(forms.ModelForm):
    class Meta:
        model = PaymentFeature
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter Payment Feature name"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Brief description"}),
        }

    def clean_name(self):
        """Ensure unique payment feature names."""
        name = self.cleaned_data.get("name")

        # Check for existing payment feature with the same name (case insensitive)
        if PaymentFeature.objects.filter(Q(name=name)).exists():
            raise forms.ValidationError("A payment feature with this name already exists.")

        return name

    def save(self, commit=True):
        """Override save method to save the name in uppercase."""
        payment_feature = super().save(commit=False)
        payment_feature.name = payment_feature.name.upper()  # Save name in uppercase

        if commit:
            payment_feature.save()

        return payment_feature