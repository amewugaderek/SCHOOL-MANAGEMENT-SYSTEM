from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils.text import slugify

User = get_user_model()


class Department(models.Model):
    name = models.CharField(max_length=255,
                            unique=True)  # Ensure uniqueness globally or modify for school-specific uniqueness
    description = models.TextField(null=True, blank=True)

    head = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='departments_headed',
        help_text="Head of Department"
    )

    department_icon = models.ImageField(
        upload_to='banners',
        null=True,
        blank=True,
        help_text="The banner image of the department."
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        ordering = ['name'] # Order departments alphabetically
        db_table = 'departments'
        verbose_name = "Department"
        verbose_name_plural = "Departments"

    def __str__(self):
        return self.name

    def clean(self):
        """
        Ensure that the department name is unique.
        """
        if Department.objects.filter(name=self.name).exclude(pk=self.pk).exists():
            raise ValidationError({'name': 'This department already exists.'})

    def save(self, *args, **kwargs):
        """
        Generate a unique slug before saving the department.
        """
        if not self.slug:
            base_slug = slugify(self.name)
            unique_slug = base_slug

            # Ensure slug uniqueness
            counter = 1
            while Department.objects.filter(slug=unique_slug).exclude(pk=self.pk).exists():
                unique_slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = unique_slug

        self.full_clean()  # Ensure model validation runs before saving
        super().save(*args, **kwargs)
