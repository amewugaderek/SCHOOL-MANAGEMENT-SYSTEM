from django.db import models
from django.utils.text import slugify

from authentication.models import User
from .Subject import Subject

class GradeClassSubject(models.Model):
    """Represents subjects assigned to specific grade classes."""

    grade_class = models.ForeignKey(
        'GradeClass',
        on_delete=models.CASCADE,
        related_name="subjects",
        help_text="The class this subject is assigned to."
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="class_subjects",
        help_text="The subject being taught in this class."
    )
    subject_teacher = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subject_teacher",
        help_text="The teacher assigned to this subject."
    )
    slug = models.SlugField(unique=True,max_length=255, blank=True, help_text="Auto-generated slug for the subject-class pair.")

    class Meta:
        db_table = 'class_subject'
        ordering = ["grade_class", "subject"]
        verbose_name = "Class Subject"
        verbose_name_plural = "Class Subjects"
        constraints = [
            models.UniqueConstraint(fields=["grade_class", "subject"], name="unique_grade_class_subject")
        ]

    def __str__(self):
        return f"{self.grade_class} - {self.subject}"

    def save(self, *args, **kwargs):
        """Auto-generate a unique slug before saving."""
        if not self.slug:
            base_slug = slugify(f"{self.grade_class}-{self.subject}")
            self.slug = self._generate_unique_slug(base_slug)
        super().save(*args, **kwargs)

    def _generate_unique_slug(self, base_slug):
        """Ensures slug uniqueness by appending numbers if necessary."""
        slug = base_slug
        counter = 1
        while GradeClassSubject.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug
