
from django.db import models

from account.models.Student import Student
from phonenumber_field.modelfields import PhoneNumberField


class PickUpPerson(models.Model):
    """Model to store pickup persons for a student."""

    RELATIONSHIP_CHOICES = [
        ("Parent", "Parent"),
        ("Sibling", "Sibling"),
        ("Relative", "Relative"),
        ("Guardian", "Guardian"),
        ("Other", "Other"),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="pickup_person",
        verbose_name="Student",
        null=False,
        blank=False,
        default=1

    )

    # Primary Pickup Person
    name = models.CharField(
        max_length=100,
        null=False,
        blank=False,
        verbose_name="Primary Pickup Person Name"
    )
    phone = PhoneNumberField(
        region="GH",  # Adjust based on your country (e.g., "US")
        null=False,
        blank=False,
        verbose_name="Primary Pickup Person Phone"
    )
    relationship = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="Primary Pickup Person Relationship"
    )



    class Meta:
        verbose_name = "Pick-Up Person"
        verbose_name_plural = "Pick-Up Persons"

    def __str__(self):
        return f"Pickup Persons for {self.student.first_name} {self.student.last_name}"