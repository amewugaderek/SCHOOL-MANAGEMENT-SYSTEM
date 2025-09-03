from django.db import models
from django.core.validators import EmailValidator, URLValidator
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.urls import reverse
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderUnavailable

from school.models import AcademicYear, AcademicTerm


class SchoolType(models.TextChoices):
    PRE_SCHOOL = 'PRE_SCHOOL_ONLY', 'Pre-School'
    PRIMARY = 'PRIMARY_AND_JHS', 'Primary School and JHS'
    SECONDARY = 'SECONDARY_ONLY', 'Secondary School'
    TECHNICAL = 'TECHNICAL_VOCATIONAL', 'Technical/Vocational School'
    SPECIAL = 'SPECIAL_NEEDS', 'Special Needs School'


class SchoolInformation(models.Model):
    # School Details
    name = models.CharField(max_length=255, unique=True, db_index=True, help_text="The official name of the school.")
    motto = models.CharField(max_length=255, null=True, blank=True, help_text="The motto of the school.")
    address = models.CharField(max_length=255, help_text="The physical address of the school.")
    city = models.CharField(max_length=100, null=True, blank=True, help_text="The city of the school.")
    state = models.CharField(max_length=100, null=True, blank=True, help_text="The state or region of the school.")
    country = models.CharField(max_length=100, null=True, blank=True, help_text="The country of the school.")
    postal_code = models.CharField(max_length=20, null=True, blank=True, help_text="The postal code of the school.")
    school_type = models.CharField(max_length=20, choices=SchoolType.choices, default=SchoolType.SECONDARY, help_text="The type of school.")
    school_code = models.CharField(max_length=20, unique=True, null=True, blank=True, help_text="The unique code assigned to the school.")
    established_year = models.PositiveIntegerField(null=True, blank=True, help_text="Year the school was established.")
    accreditation = models.CharField(max_length=255, null=True, blank=True, help_text="Accreditation details.")

    # Geolocation
    latitude = models.FloatField(null=True, blank=True, help_text="Latitude coordinate of the school.")
    longitude = models.FloatField(null=True, blank=True, help_text="Longitude coordinate of the school.")

    # Contact Details
    landline = models.CharField(max_length=15, null=True, blank=True, help_text="The landline number of the school.")
    mobile = models.CharField(max_length=15, null=True, blank=True, help_text="The mobile number of the school.")
    email = models.EmailField(unique=True, validators=[EmailValidator()], help_text="The email address of the school.")
    secondary_email = models.EmailField(null=True, blank=True, validators=[EmailValidator()], help_text="Secondary email address.")
    website = models.URLField(null=True, blank=True, validators=[URLValidator()], help_text="The website URL of the school.")

    # Branding
    logo = models.ImageField(upload_to='logo', null=True, blank=True, help_text="The logo of the school.")
    slug = models.SlugField(unique=True, blank=True, help_text="The slug for the school's URL.")
    school_banner = models.ImageField(upload_to='banners', null=True, blank=True, help_text="The banner image of the school.")
    mission_statement = models.TextField(null=True, blank=True, help_text="The mission statement of the school.")

    # Social Media Links
    facebook = models.URLField(null=True, blank=True, validators=[URLValidator()], default="", help_text="The Facebook page URL of the school.")
    twitter = models.URLField(null=True, blank=True, validators=[URLValidator()], default="", help_text="The Twitter profile URL of the school.")
    instagram = models.URLField(null=True, blank=True, validators=[URLValidator()], default="", help_text="The Instagram profile URL of the school.")
    linkedin = models.URLField(null=True, blank=True, validators=[URLValidator()], default="", help_text="The LinkedIn profile URL of the school.")

    # Operational Details
    student_capacity = models.PositiveIntegerField(null=True, blank=True, help_text="Maximum student capacity.")
    school_hours = models.CharField(max_length=100, null=True, blank=True, help_text="School operating hours, e.g., 8:00 AM - 3:00 PM.")

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'school_information'
        verbose_name = 'School Information'
        verbose_name_plural = 'Schools Information'
        unique_together = [('name', 'school_code')]

    def __str__(self):
        return f"{self.name} ({self.school_type})"

    def get_absolute_url(self):
        return reverse('school_detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if self.address and not (self.latitude and self.longitude):
            try:
                geolocator = Nominatim(user_agent="school_management")
                location = geolocator.geocode(self.address, timeout=10)
                if location:
                    self.latitude = location.latitude
                    self.longitude = location.longitude
            except (GeocoderTimedOut, GeocoderUnavailable) as e:
                print(f"Geocoding failed for {self.address}: {e}")
        super().save(*args, **kwargs)

class SchoolConfig(models.Model):
    school = models.OneToOneField(
        SchoolInformation,
        on_delete=models.CASCADE,
        related_name="config",
        help_text="The school associated with this configuration."
    )
    current_session = models.ForeignKey(
        AcademicYear,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        help_text="The current academic session."
    )
    current_term = models.ForeignKey(
        AcademicTerm,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        help_text="The current academic term."
    )
    is_active = models.BooleanField(default=True, help_text="Is this school currently active?")
    created_at = models.DateTimeField(auto_now_add=True, help_text="The date this configuration was created.")
    updated_at = models.DateTimeField(auto_now=True, help_text="The last time this configuration was updated.")

    class Meta:
        db_table = 'school_config'
        verbose_name = 'School Configuration'
        verbose_name_plural = 'School Configurations'

    def __str__(self):
        return f"{self.school.name} - {self.current_session} ({self.current_term})"