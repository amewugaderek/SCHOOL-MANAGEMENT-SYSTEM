from django.db import models
from django.core.validators import RegexValidator


class Student(models.Model):
    """Student model without login access"""

    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ]

    first_name = models.CharField(max_length=100, verbose_name="First Name")
    middle_name = models.CharField(max_length=100, null=True, blank=True, verbose_name="Middle Name")
    last_name = models.CharField(max_length=100, verbose_name="Last Name")

    @property
    def full_name(self):
        """Return the full name of the student"""
        return f"{self.first_name} {self.middle_name or ''} {self.last_name}".strip()
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date of Birth")


    gender = models.CharField(
        choices=GENDER_CHOICES,
        max_length=10,
        null=True,
        blank=True,
        verbose_name="Gender"
    )

    language_spoken = models.CharField(max_length=100, null=True, blank=True, verbose_name="Language Spoken")
    religion = models.CharField(max_length=100, null=True, blank=True, verbose_name="Religion")

    bus_stop_location = models.CharField(max_length=255, null=True, blank=True, verbose_name="Bus Stop Location")

    nationality = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        validators=[RegexValidator(r'^[A-Za-z ]+$', "Nationality should only contain letters and spaces.")],
        verbose_name="Nationality"
    )

    previous_school = models.CharField(max_length=255, null=True, blank=True, verbose_name="Previous School")

    profile_pic = models.ImageField(
        upload_to="student_pics/",
        null=True,
        blank=True,
        default="student_pics/default.jpg",
        verbose_name="Profile Picture"
    )

    medical_report = models.FileField(
        upload_to="medical_reports/",
        null=True,
        blank=True,
        default="medical_reports/default.pdf",
        verbose_name="Medical Report"
    )

    birt_certificate = models.FileField(
        upload_to="birth_certificates/",
        null=True,
        blank=True,
        default="birth_certificates/default.pdf",
        verbose_name="Birth Certificate"
    )

    nhis_card = models.FileField(
        upload_to="nhis_cards/",
        null=True,
        blank=True,
        default="nhis_cards/default.pdf",
        verbose_name="NHIS Card"
    )
    termly_report = models.FileField(
        upload_to="termly_reports/",
        null=True,
        blank=True,
        default="termly_reports/default.pdf",
        verbose_name="Termly Report"
    )

    is_admitted = models.BooleanField(default=False, verbose_name="Is Admitted")

    def get_full_name(self):
        """Return the properly formatted full name of the user.

        Handles cases where middle name might be None or empty string.
        Returns a clean string without extra spaces between names.
        """
        name_parts = [self.first_name, self.middle_name, self.last_name]
        return ' '.join(part for part in name_parts if part and part.strip())

    slug = models.SlugField(unique=True, blank=True, verbose_name="Student Slug")

    def get_class(self):
        """Return the first enrolled class for the student, if any.
        Uses the ManyToMany related name to avoid exceptions when multiple classes exist.
        """
        # Using the reverse relation is safer and more efficient
        return self.enrolled_classes.first()

    class Meta:
        db_table = "students"
        verbose_name = "Student"
        verbose_name_plural = "Students"

    def save(self, *args, **kwargs):
        """Auto-generate slug based on student's full name"""
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(f"{self.first_name}-{self.last_name}")
        super().save(*args, **kwargs)


    def __str__(self):
        """Return a readable name representation"""
        return f"{self.first_name} {self.middle_name or ''} {self.last_name}- {self.nationality or 'Unknown'}"

