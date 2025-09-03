from django.db import models
from account.models.Student import Student
from phonenumber_field.modelfields import PhoneNumberField
from django.core.validators import EmailValidator

class Guardian(models.Model):
    """Model to store student guardian information."""

    RELATIONSHIP_CHOICES = [
        ("Father", "Father"),
        ("Mother", "Mother"),
        ("Uncle", "Uncle"),
        ("Aunt", "Aunt"),
        ("Grandparent", "Grandparent"),
        ("Sibling", "Sibling"),
        ("Guardian", "Guardian"),
        ("Other", "Other"),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="guardians",
        verbose_name="Student"
    )

    name = models.CharField(
        max_length=100,
        null=False,
        blank=False,
        verbose_name="Guardian Name",
        default='No name'
    )

    phone =  models.CharField(max_length=15, null=True, blank=True)

    email = models.EmailField(
        max_length=100,
        null=True,
        blank=True,
        validators=[EmailValidator()],
        verbose_name="Guardian Email"
    )

    address = models.TextField(
        null=True,
        blank=True,
        default="No address provided",
        verbose_name="Guardian Address"
    )

    relationship = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="Guardian Relationship"
    )

    class Meta:
        verbose_name = "Guardian"
        verbose_name_plural = "Guardians"
        db_table = "guardians"

    def __str__(self):
        return self.name if self.name else "Unnamed Guardian"
