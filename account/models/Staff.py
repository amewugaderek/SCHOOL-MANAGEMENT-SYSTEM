import datetime

from django.db import models
from django.core.exceptions import ValidationError
from authentication.models import User
from django.utils.translation import gettext_lazy as _
from datetime import date
import datetime

def validate_year(value):
    """Validate that year is not in the future"""
    if value.year > datetime.date.today().year:
        raise ValidationError(_("Year completed cannot be in the future (%(year)s)."), 
                            params={'year': value.year})

class EducationalBackground(models.Model):
    """Model for tracking staff educational qualifications"""
    
    LEVEL_CHOICES = (
        ('NONE', _('None')),
       
        ('DIPLOMA', _('Diploma')),
        ('DEGREE', _('Degree')),
        ('MASTER', _('Masters')),
        ('PHD', _('PhD')),
        ('PROF', _('Professor')),
        ('CERTIFICATE', _('Certificate')),
        ('VOCATIONAL', _('Vocational Training')),
    )

    QUALIFICATION_TYPE = (
        ('ACADEMIC', _('Academic')),
        ('PROFESSIONAL', _('Professional')),
        ('TECHNICAL', _('Technical')),
    )

    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='educational_backgrounds',
        verbose_name=_('staff member')
    )
    level_of_education = models.CharField(
        _('education level'),
        choices=LEVEL_CHOICES, 
        max_length=20
    )
    qualification_type = models.CharField(
        _('qualification type'),
        choices=QUALIFICATION_TYPE,
        max_length=20,
        default='ACADEMIC'
    )
    institution = models.CharField(
        _('institution'),
        max_length=255,
        help_text=_("Name of school/university/training institution")
    )
   
    year_completed = models.DateField(
        _('completion year'),
        validators=[validate_year],
        help_text=_("Date when qualification was completed")
    )
   
    
    training_courses = models.TextField(
        _('additional courses'),
        null=True, 
        blank=True,
        help_text=_("Any additional short courses or training programs")
    )
    major_specialization = models.CharField(
        _('major/specialization'),
        max_length=255,
        null=True,
        blank=True
    )
  
    class Meta:
        verbose_name = _('Educational Background')
        verbose_name_plural = _('Educational Backgrounds')
        ordering = ['-year_completed']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_level_of_education_display()}"

    def clean(self):
        super().clean()
        if self.year_started and self.year_completed and self.year_started > self.year_completed:
            raise ValidationError(_("Start year cannot be after completion year."))


# class FinancialInformation(models.Model):
#     """Model for tracking staff financial and identification details"""
    
#     BANK_CHOICES = (
#         ('GCB', _('GCB Bank')),
#         ('BARCLAYS', _('Absa Bank')),
#         ('STANBIC', _('Stanbic Bank')),
#         ('ECOBANK', _('Ecobank')),
#         ('FIDELITY', _('Fidelity Bank')),
#         ('GTBANK', _('GT Bank')),
#         ('ZENITH', _('Zenith Bank')),
#         ('CALBANK', _('CAL Bank')),
#         ('ADB', _('ADB Bank')),
#         ('OTHER', _('Other Bank')),
#     )

#     user = models.OneToOneField(
#         User, 
#         on_delete=models.CASCADE, 
#         related_name='financial_information',
#         verbose_name=_('staff member')
#     )
#     ssnit_number = models.CharField(
#         _('SSNIT number'),
#         max_length=20, 
#         unique=True, 
#         null=True, 
#         blank=True,
#         help_text=_("Social Security and National Insurance Trust number")
#     )
    
#     bank_name = models.CharField(
#         _('bank name'),
#         max_length=100, 
#         null=True, 
#         blank=True,
#         choices=BANK_CHOICES
#     )
#     bank_account_number = models.CharField(
#         _('account number'),
#         max_length=20, 
#         null=True, 
#         blank=True
#     )
#     bank_branch = models.CharField(
#         _('bank branch'),
#         max_length=100, 
#         null=True, 
#         blank=True
#     )
#     national_id_number = models.CharField(
#         _('national ID'),
#         max_length=20, 
#         unique=True, 
#         null=True, 
#         blank=True,
#         help_text=_("Ghana Card number or other national identification")
#     )
#     passport_number = models.CharField(
#         _('passport number'),
#         max_length=20, 
#         unique=True, 
#         null=True, 
#         blank=True
#     )
#     passport_expiry = models.DateField(
#         _('passport expiry'),
#         null=True,
#         blank=True
#     )
#     nhis_number = models.CharField(
#         _('NHIS number'),
#         max_length=20,
#         null=True,
#         blank=True,
#         help_text=_("National Health Insurance Scheme number")
#     )
#     salary_scale = models.CharField(
#         _('salary scale'),
#         max_length=50,
#         null=True,
#         blank=True
#     )
#     salary_level = models.CharField(
#         _('salary level'),
#         max_length=50,
#         null=True,
#         blank=True
#     )
#     basic_salary = models.DecimalField(
#         _('basic salary'),
#         max_digits=10,
#         decimal_places=2,
#         null=True,
#         blank=True
#     )
#     allowances = models.JSONField(
#         _('allowances'),
#         null=True,
#         blank=True,
#         default=dict,
#         help_text=_("JSON structure of various allowances")
#     )
#     deductions = models.JSONField(
#         _('deductions'),
#         null=True,
#         blank=True,
#         default=dict,
#         help_text=_("JSON structure of various deductions")
#     )
#     tax_information = models.JSONField(
#         _('tax information'),
#         null=True,
#         blank=True,
#         default=dict
#     )

#     class Meta:
#         verbose_name = _('Financial Information')
#         verbose_name_plural = _('Financial Information')

#     def __str__(self):
#         return f"{self.user.get_full_name()} - Financial Info"

#     def save(self, *args, **kwargs):
#         """Normalize identification numbers before saving"""
#         if self.national_id_number:
#             self.national_id_number = self.national_id_number.upper().strip()
#         if self.passport_number:
#             self.passport_number = self.passport_number.upper().strip()
#         if self.ssnit_number:
#             self.ssnit_number = self.ssnit_number.upper().strip()
#         if self.tin_number:
#             self.tin_number = self.tin_number.upper().strip()
#         super().save(*args, **kwargs)

#     def clean(self):
#         super().clean()
#         if self.passport_expiry and self.passport_expiry < date.today():
#             raise ValidationError(_("Passport has expired. Please renew."))


class PerformanceReview(models.Model):
    """Model for tracking staff performance evaluations"""
    
    RATING_CHOICES = (
        (1, _('Unsatisfactory')),
        (2, _('Needs Improvement')),
        (3, _('Meets Expectations')),
        (4, _('Exceeds Expectations')),
        (5, _('Outstanding')),
    )

    REVIEW_TYPE_CHOICES = (
        ('ANNUAL', _('Annual Review')),
        ('PROBATION', _('Probation Review')),
        ('PROMOTION', _('Promotion Review')),
        ('SPECIAL', _('Special Assessment')),
    )

    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='performance_reviews',
        verbose_name=_('staff member')
    )
    review_date = models.DateField(
        _('review date'),
        default=date.today
    )
    review_type = models.CharField(
        _('review type'),
        max_length=20,
        choices=REVIEW_TYPE_CHOICES,
        default='ANNUAL'
    )
    reviewer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='conducted_reviews',
        verbose_name=_('reviewer')
    )
    overall_rating = models.PositiveSmallIntegerField(
        _('overall rating'),
        choices=RATING_CHOICES,
        null=True,
        blank=True
    )
    strengths = models.TextField(
        _('strengths'),
        null=True,
        help_text=_("Key strengths and positive attributes")
    )
    areas_for_improvement = models.TextField(
        _('areas for improvement'),
        null=True,
        help_text=_("Areas needing development or improvement")
    )
    goals = models.TextField(
        _('goals'),
        help_text=_("Goals for the next review period"),
        null=True,
        blank=True
    )
    comments = models.TextField(
        _('additional comments'),
        null=True,
        blank=True
    )
    is_confidential = models.BooleanField(
        _('confidential'),
        default=True,
        help_text=_("Mark if this review should have restricted access")
    )
    supporting_documents = models.FileField(
        _('supporting documents'),
        upload_to='staff/reviews/',
        null=True,
        blank=True,
        help_text=_("Any supporting documents for this review")
    )
    next_review_date = models.DateField(
        _('next review date'),
        null=True,
        blank=True
    )

    class Meta:
        verbose_name = _('Performance Review')
        verbose_name_plural = _('Performance Reviews')
        ordering = ['-review_date']

    def __str__(self):
        full_name = self.user.get_full_name() or self.user.email
        return f"{full_name} - {self.get_review_type_display()} ({self.review_date})"

    def clean(self):
        super().clean()
        if self.next_review_date and self.next_review_date <= self.review_date:
            raise ValidationError(_("Next review date must be after current review date."))
        if self.reviewer and self.reviewer == self.user:
            raise ValidationError(_("A staff member cannot review their own performance."))


class StaffEmergencyContact(models.Model):
    """Model for staff emergency contact information"""
    
    RELATIONSHIP_CHOICES = (
        ('SPOUSE', _('Spouse')),
        ('PARENT', _('Parent')),
        ('SIBLING', _('Sibling')),
        ('CHILD', _('Child')),
        ('FRIEND', _('Friend')),
        ('OTHER', _('Other Relative')),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='emergency_contacts',
        verbose_name=_('staff member')
    )
    full_name = models.CharField(
        _('full name'),
        max_length=255
    )
    relationship = models.CharField(
        _('relationship'),
        max_length=20,
        choices=RELATIONSHIP_CHOICES
    )
    phone_number = models.CharField(
        _('phone number'),
        max_length=20
    )
    alternative_phone = models.CharField(
        _('alternative phone'),
        max_length=20,
        null=True,
        blank=True
    )
    email = models.EmailField(
        _('email address'),
        null=True,
        blank=True
    )
    address = models.TextField(
        _('address')
    )
    is_primary = models.BooleanField(
        _('primary contact'),
        default=False,
        help_text=_('Mark this contact as the primary emergency contact')
    )

    class Meta:
        verbose_name = _('Emergency Contact')
        verbose_name_plural = _('Emergency Contacts')
        ordering = ['-is_primary', 'full_name']

    def __str__(self):
        return f"{self.full_name} ({self.get_relationship_display()}) - {self.user.get_full_name()}"

    def clean(self):
        super().clean()
        if self.is_primary and StaffEmergencyContact.objects.filter(
            user=self.user, is_primary=True
        ).exclude(pk=self.pk).exists():
            raise ValidationError(_("There can only be one primary emergency contact per staff member."))