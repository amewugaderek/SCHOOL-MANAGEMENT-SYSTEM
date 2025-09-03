from django import forms
from django.utils.translation import gettext_lazy as _

from financial.models import FeeType
from financial.models.FeeStructure import FeeStructure
from school.models import GradeClass, AcademicYear, AcademicTerm


class FeeStructureForm(forms.ModelForm):
    grade_level = forms.ModelMultipleChoiceField(
        queryset=GradeClass.objects.all(),
        widget=forms.CheckboxSelectMultiple(),
        required=False,  # If the subject is optional
    )
    is_active = forms.BooleanField(
    required=False,
    widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    label=_('Active'),
)

    class Meta:
        model = FeeStructure
        fields = ['fee_type', 'grade_level',  'academic_term', 'amount', 'is_active']
        widgets = {
            'fee_type': forms.Select(attrs={'class': 'form-control'}),
            'academic_term': forms.Select(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
        }
        labels = {
            'fee_type': _('Fee Type'),
            'grade_level': _('Grade Level'),
            'academic_term': _('Academic Term'),
            'amount': _('Amount'),
            'is_active': _('Active'),
        }
        help_texts = {
            'fee_type': _('Select the type of fee (e.g., Tuition, Bus Fee).'),
            'grade_level': _('Optional: Select a grade level if this fee is specific to one.'),
            'academic_term': _('Optional: Select a term if this fee is term-specific.'),
            'amount': _('Enter the fee amount (e.g., 1000.00).'),
            'is_active': _('Check to make this fee structure active.'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure only active related objects are available
        self.fields['fee_type'].queryset = FeeType.objects.all()
        self.fields['grade_level'].queryset = GradeClass.objects.all()
        self.fields['academic_term'].queryset = AcademicTerm.objects.filter(is_active=True)
        # Set empty label for nullable fields
        self.fields['grade_level'].empty_label = 'All Grades'
        self.fields['academic_term'].empty_label = 'All Terms'

    def clean(self):
        cleaned_data = super().clean()
        academic_year = cleaned_data.get('academic_year')
        academic_term = cleaned_data.get('academic_term')

        # Validate academic_term belongs to academic_year
        if academic_term and academic_year:
            if academic_term.academic_year != academic_year:
                self.add_error(
                    'academic_term',
                    _('The selected term does not belong to the chosen academic year.')
                )

        # Validate amount
        amount = cleaned_data.get('amount')
        if amount is not None and amount < 0:
            self.add_error('amount', _('Amount cannot be negative.'))

        return cleaned_data