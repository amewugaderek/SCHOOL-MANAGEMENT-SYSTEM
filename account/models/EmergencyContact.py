
from account.models.Student import Student
from authentication.models import User
from django.db import models
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError

class EmergencyContact(models.Model):
    """Model to store emergency contacts for students and staff."""
    RELATIONSHIP_CHOICES = [
        ("Parent", "Parent"),
        ("Sibling", "Sibling"),
        ("Relative", "Relative"),
        ("Guardian", "Guardian"),
        ("Friend", "Friend"),
        ("Other", "Other"),
    ]

    staff = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="staff_emergency_contacts",
        null=True,
        blank=True,
        verbose_name="Staff"
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="emergency_contacts",
        null=True,
        blank=True,
        verbose_name="Student"
    )

    name = models.CharField(
        max_length=100,
        null=False,
        blank=False,
        verbose_name="Emergency Contact Name"
    )

    phone = models.CharField(max_length=15, null=True, blank=True)
    relationship = models.CharField(
        max_length=50,
        choices=RELATIONSHIP_CHOICES,
        null=False,
        blank=False,
        verbose_name="Relationship"
    )

    address = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        default="No address provided",
        verbose_name="Emergency Contact Address"
    )

    class Meta:
        verbose_name = "Emergency Contact"
        verbose_name_plural = "Emergency Contacts"
        db_table = "emergency_contacts"

    def clean(self):
        """Ensure that either staff or student is provided, but not both."""
        if not self.student and not self.staff:
            raise ValidationError("An emergency contact must be linked to either a student or a staff member.")
        if self.student and self.staff:
            raise ValidationError("An emergency contact cannot be linked to both a student and a staff member.")

    def __str__(self):
        return f"{self.name} ({self.get_relationship_display()}) - {self.phone}"