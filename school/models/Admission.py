from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from django.core.validators import MinLengthValidator, RegexValidator
from django.db.models import Max
from authentication.models import User
from school.models.GradeClass import GradeChoices
from account.models.Student import Student

class Admission(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('WAITLISTED', 'Waitlisted'),
    ]

    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        related_name="admission",
        verbose_name="Student Record"
    )

    admission_number = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        verbose_name="Admission ID",
        help_text="Automatically generated admission number"
    )
    application_date = models.DateTimeField(auto_now_add=True, verbose_name="Application Date")


    academic_year = models.CharField(
        max_length=9,
        validators=[
            RegexValidator(
                regex=r'^\d{4}/\d{4}$',
                message="Academic year must be in format YYYY/YYYY (e.g., 2024/2025)"
            )
        ],
        verbose_name="Academic Year",
        help_text="Format: YYYY/YYYY (e.g., 2024/2025)"
    )
    class_name = models.CharField(
        max_length=50,
        validators=[MinLengthValidator(2)],
        verbose_name="Class Name",
        help_text="Name of the class the student is admitted to",
        null=True,
        blank=True

    )


    grade_level = models.CharField(
        max_length=20,
        choices=GradeChoices,
        verbose_name="Grade Level"
    )
    examination_score = models.IntegerField(default=0)

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="PENDING",
        verbose_name="Admission Status"
    )

    slug = models.SlugField(
        unique=True,
        blank=True,
        max_length=100,
        help_text="URL-friendly identifier"
    )

    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_admissions',
        verbose_name="Approved By"
    )

    approval_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Approval Date"
    )

    rejection_reason = models.TextField(
        blank=True,
        null=True,
        max_length=500,
        verbose_name="Rejection Comments"
    )

    class Meta:
        db_table = 'admissions'
        verbose_name = "Admission Record"
        verbose_name_plural = "Admission Records"
        ordering = ['-approval_date', 'student__last_name']
        permissions = [
            ("approve_admission", "Can approve admission applications"),
            ("reject_admission", "Can reject admission applications"),
        ]

    def save(self, *args, **kwargs):
        """Auto-generate admission number and slug before saving."""
        if not self.admission_number:
            self.admission_number = self.generate_admission_number()
        if not self.slug:
            self.slug = slugify(f"{self.student.full_name}-{self.admission_number}")

        # Record approval timestamp if status changed to APPROVED
        if self.pk:  # Only for existing records
            original = Admission.objects.get(pk=self.pk)
            if original.status != 'APPROVED' and self.status == 'APPROVED':
                self.approval_date = timezone.now()

        super().save(*args, **kwargs)

    def generate_admission_number(self):
        """
        Generate a unique admission number in format: SCH-YYYY-BXXXXX
        Where:
        - SCH: School prefix
        - YYYY: Current year
        - BXXXXX: 5-digit sequential number (Basic level)
        - JXXXXX: 5-digit sequential number (JHS level)
        """
        prefix = "ADM"
        year = timezone.now().year

        # Get the highest current number
        last_number = Admission.objects.filter(
            admission_number__startswith=f"{prefix}{year}"
        ).aggregate(Max('admission_number'))['admission_number__max']

        if last_number:
            sequence = int(last_number[-5:]) + 1
        else:
            sequence = 1

        return f"{prefix}{year}{sequence:05d}"

    def is_approved(self):
        return self.status == 'APPROVED'

    is_approved.boolean = True
    is_approved.short_description = 'Approved?'

    def __str__(self):
        return f"{self.student} ({self.admission_number}) - {self.get_status_display()}"

    @property
    def current_status(self):
        """Human-readable status with color coding for admin interface"""
        status_map = {
            'PENDING': ('Pending', 'orange'),
            'APPROVED': ('Approved', 'green'),
            'REJECTED': ('Rejected', 'red'),
            'WAITLISTED': ('Waitlisted', 'blue'),
        }
        return status_map.get(self.status, (self.status, 'gray'))