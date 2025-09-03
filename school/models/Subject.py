from django.db import models
from django.utils.text import slugify

from django.core.exceptions import ValidationError


class Subject(models.Model):
    class SubjectType(models.TextChoices):
        CORE = 'core', 'Core'
        ELECTIVE = 'elective', 'Elective'
        OPTIONAL = 'optional', 'Optional'

    name = models.CharField(max_length=255)
    department = models.ForeignKey(
        'Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subjects'
    )
    description = models.TextField(null=True, blank=True)
    subject_type = models.CharField(
        max_length=20,
        choices=SubjectType.choices,
        default=SubjectType.CORE
    )
    book_cover = models.ImageField(
        upload_to='subject_covers/',
        default='subject_covers/book-cover.jpg',
        null=True,
        blank=True
    )
    slug = models.SlugField(unique=True, blank=True, editable=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['name', 'department'],
                name='unique_subject_per_department'
            )
        ]
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1

            while Subject.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        self.full_clean()  # Ensure all fields are validated before save
        super().save(*args, **kwargs)

    def __str__(self):
        dept = self.department.name if self.department else 'No Department'
        return f"{self.name} ({dept})"