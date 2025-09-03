import datetime

from django.contrib.auth.models import AbstractUser, Group, Permission
from django.core.exceptions import ValidationError
from django.db import models

from django.contrib.auth.base_user import BaseUserManager
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.db import transaction
class StaffManager(BaseUserManager):
    def create_user(self, email, password=None, user_type="NON-TEACHING", **extra_fields):
        """Create and return a regular staff user with an email and password."""
        if not email:
            raise ValueError('Users must have an email address')

        email = self.normalize_email(email)
        extra_fields["username"] = email  # Ensure username is set

        user = self.model(email=email, user_type=user_type, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, user_type="TEACHING", **extra_fields):
        """Create and return a superuser."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, user_type, **extra_fields)


class User(AbstractUser):
    """Custom user model with email as both username and primary identifier"""
    
    # Constants for field lengths
    NAME_MAX_LENGTH = 100
    GENDER_MAX_LENGTH = 10
    MARITAL_STATUS_MAX_LENGTH = 10
    BLOOD_GROUP_MAX_LENGTH = 5
    PHONE_MAX_LENGTH = 15
    ADDRESS_MAX_LENGTH = 255
    ROLE_MAX_LENGTH = 50
    TYPE_MAX_LENGTH = 20
    
    # Choice Constants
    MARITAL_STATUS_CHOICES = (
        ('SINGLE', 'Single'),
        ('MARRIED', 'Married'),
        ('DIVORCED', 'Divorced'),
        ('WIDOWED', 'Widowed'),
    )
    
    # Role categories with clear grouping
    ROLE_CHOICES = (
        # Default and unassigned
        ("", _("Select Role")),
        ("NOT_ASSIGNED", _("Not Assigned")),
        
        # Leadership Roles
        ("HEAD_MASTER", _("Headmaster/Principal")),
        ("ASSISTANT_HEAD", _("Assistant Headmaster")),
        
        # Academic Roles
        ("HOD", _("Head of Department (HOD)")),
        ("CLASS_TEACHER", _("Class Teacher")),
        ("SUBJECT_TEACHER", _("Subject Teacher")),
        # ("TEACHING_ASSISTANT", _("Teaching Assistant")),
        
        # Administration Roles
        ("ADMINISTRATOR", _("System Administrator")),
        ("SCHOOL_SECRETARY", _("School Secretary")),
        ("ADMISSIONS_OFFICER", _("Admissions Officer")),
        ("REGISTRAR", _("Registrar")),
        ("FINANCE_OFFICER", _("Finance Officer")),
        
        # # Support Services
        # ("LIBRARIAN", _("Librarian")),
        # ("ICT_OFFICER", _("ICT Officer")),
        # ("COUNSELOR", _("Counselor")),
        # ("NURSE", _("School Nurse")),
        # ("SECURITY_PERSONNEL", _("Security Personnel")),
        # ("MAINTENANCE_STAFF", _("Maintenance Staff")),
    )

    GENDER_CHOICES = (
        ('male', _('Male')),
        ('female', _('Female')),
    )
    
    TYPE_CHOICES = (
        ('TEACHING', _('Teaching')),
        ('NON-TEACHING', _('Non-Teaching')),
    )

    # User Type
    user_type = models.CharField(
        max_length=TYPE_MAX_LENGTH,
        choices=TYPE_CHOICES,
        default="NON-TEACHING"
    )

    # Personal Information
    first_name = models.CharField(max_length=NAME_MAX_LENGTH, null=True, blank=True)
    last_name = models.CharField(max_length=NAME_MAX_LENGTH, null=True, blank=True)
    middle_name = models.CharField(max_length=NAME_MAX_LENGTH, null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(
        choices=GENDER_CHOICES,
        max_length=GENDER_MAX_LENGTH,
        null=True,
        blank=True
    )
    marital_status = models.CharField(
        choices=MARITAL_STATUS_CHOICES,
        max_length=MARITAL_STATUS_MAX_LENGTH,
        null=True,
        blank=True
    )
    profile_pic = models.ImageField(
        upload_to='profile_pics/',
        null=True,
        blank=True,
        default='profile/profile-default.webp',
        help_text=_("Upload a profile picture (max 2MB, 500x500px recommended)")
    )
    blood_group = models.CharField(max_length=BLOOD_GROUP_MAX_LENGTH, null=True, blank=True)
    known_allergies = models.TextField(null=True, blank=True)
    staff_number = models.CharField(max_length=20, unique=True, editable=False, null=True)
    role = models.CharField(
        choices=ROLE_CHOICES,
        default='NOT_ASSIGNED',
        max_length=ROLE_MAX_LENGTH
    )
    
    # Contact Information
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=PHONE_MAX_LENGTH, null=True, blank=True)
    address = models.CharField(max_length=ADDRESS_MAX_LENGTH, null=True, blank=True)

    # System and Access Information
    has_login_access = models.BooleanField(default=True)
    slug = models.SlugField(unique=True, blank=True)
    force_password_change = models.BooleanField(
        default=True,
        help_text=_("Require user to change password on first login.")
    )

    # Notes and Miscellaneous
    notes = models.TextField(null=True, blank=True)

    objects = StaffManager()

    USERNAME_FIELD = "email"  # Email is used for login
    REQUIRED_FIELDS = ["user_type"]

    class Meta:
        db_table = "users"
        default_related_name = "users"
        verbose_name = _("User")
        verbose_name_plural = _("Users")

    def clean(self):
        """Add validation for model fields"""
        super().clean()
        
        # Validate date of birth is not in the future
        if self.date_of_birth and self.date_of_birth > timezone.now().date():
            raise ValidationError(_("Date of birth cannot be in the future."))
            
        # Validate profile picture size if uploaded
        if self.profile_pic and self.profile_pic.size > 2 * 1024 * 1024:  # 2MB
            raise ValidationError(_("Profile picture size should not exceed 2MB."))

    def save(self, *args, **kwargs):
        """Ensure username is always set to email and generate staff number/slug"""
        if not self.username:
            self.username = self.email  # Default username to email
            
        # Generate staff number if new user
        if not self.staff_number or self._state.adding:
            self.staff_number = self.generate_staff_number()
            
        # Generate slug if not set
        if not self.slug:
            base_slug = slugify(f"{self.get_full_name() or self.email}-{self.staff_number}")
            self.slug = self._generate_unique_slug(base_slug)
            
        super().save(*args, **kwargs)

    def _generate_unique_slug(self, base_slug):
        """Generate a unique slug by appending index if needed"""
        slug = base_slug
        index = 1
        
        while User.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{index}"
            index += 1
            
        return slug

    def generate_staff_number(self):
        """Generate a unique staff number based on user type (TEACHING or NON-TEACHING)."""
        # Use select_for_update() to prevent race conditions
        with transaction.atomic():
            last_staff = User.objects.filter(user_type=self.user_type)\
                                   .select_for_update()\
                                   .order_by('-id')\
                                   .first()
            
            last_number = int(last_staff.staff_number[-6:]) if last_staff and last_staff.staff_number else 0
            staff_prefix = 'TCH' if self.user_type == 'TEACHING' else 'NTCH'
            return f"{staff_prefix}{(last_number + 1):06d}"

    def __str__(self):
        """User representation - uses full name if available, otherwise email"""
        return self.get_full_name() or self.email

    # Custom groups and permissions with clear related names
    groups = models.ManyToManyField(
        Group,
        related_name="school_users",
        blank=True,
        verbose_name=_("groups"),
        help_text=_(
            "The groups this user belongs to. A user will get all permissions "
            "granted to each of their groups."
        ),
    )
    
    user_permissions = models.ManyToManyField(
        Permission,
        related_name="school_users",
        blank=True,
        verbose_name=_("user permissions"),
        help_text=_("Specific permissions for this user."),
    )

    def get_full_name(self):
        """Return the properly formatted full name of the user.
        
        Handles cases where middle name might be None or empty string.
        Returns a clean string without extra spaces between names.
        """
        name_parts = [self.first_name, self.middle_name, self.last_name]
        return ' '.join(part for part in name_parts if part and part.strip())