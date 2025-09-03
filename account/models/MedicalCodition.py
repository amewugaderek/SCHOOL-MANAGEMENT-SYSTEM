
from django.db import  models

from account.models.Student import Student
from authentication.models import User


class MedicalCondition(models.Model):
    """Medical Information for Students"""

    student = models.OneToOneField(Student, on_delete=models.CASCADE, related_name="medical_condition", null=True, blank=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="medical_condition", null=True, blank=True)
    has_medical_condition = models.BooleanField(default=False, verbose_name="Has Medical Condition")
    condition_details = models.TextField(null=True, blank=True, verbose_name="Condition Details")

    physical_disability = models.BooleanField(default=False, verbose_name="Physical Disability")
    allergies = models.TextField(null=True, blank=True, verbose_name="Allergies")

    class Meta:
        db_table = "medical_information"
        verbose_name = "Medical Condition"
        verbose_name_plural = "Medical Conditions"

    def has_any_medical_issues(self):
        """Returns True if the student has any medical issues."""
        return self.has_medical_condition or self.physical_disability or bool(self.allergies)

    def __str__(self):
        """Return a readable string representation"""
        return f"{self.student.full_name()} - {'Has Medical Issues' if self.has_any_medical_issues() else 'No Issues'}"