from django import forms
from account.models import Student
from payments.models import Payment

class PaymentForm(forms.ModelForm):
    student = forms.ModelChoiceField(
        queryset=Student.objects.filter(is_admitted=True),
        widget=forms.Select(
            attrs={
                'class': 'form-control',
                'placeholder': 'Select a student'
            }
        ),
        empty_label='Select a student'
    )

    class Meta:
        model = Payment
        fields = ['payment_feature', 'amount', 'payment_method', 'notes']
        widgets = {
            'payment_feature': forms.Select(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Select a payment feature'
                }
            ),
            'amount': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter amount (e.g., 100.00)',
                    'step': '0.01',
                    'min': '0.01'
                }
            ),
            'payment_method': forms.Select(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Select payment method'
                }
            ),
            'notes': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Enter any additional notes (optional)'
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set empty label for optional fields
        self.fields['notes'].required = False
        self.fields['payment_feature'].empty_label = 'Select a payment feature'
        self.fields['payment_method'].empty_label = 'Select a payment method'

    def clean_amount(self):
        """Ensure the amount is positive."""
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount <= 0:
            raise forms.ValidationError('Amount must be greater than zero.')
        return amount

    def clean(self):
        """Perform cross-field validation if needed."""
        cleaned_data = super().clean()
        student = cleaned_data.get('student')
        payment_feature = cleaned_data.get('payment_feature')

        if student and payment_feature:
            # Optional: Add custom validation, e.g., check if student is eligible for the payment feature
            pass

        return cleaned_data

    def save(self, commit=True):
        """Override save to handle student field appropriately."""
        instance = super().save(commit=False)
        instance.student = self.cleaned_data['student']
        if commit:
            instance.save()
        return instance