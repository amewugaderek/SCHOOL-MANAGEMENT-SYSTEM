
from school.models.SystemConfiguration import SystemConfiguration

from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.utils.text import slugify


class AcademicYear(models.Model):
    TERM_STRUCTURE_CHOICES = (
        ('terms', 'Three Terms (Term 1, Term 2, Term 3)'),
        ('semesters', 'Two Semesters (Semester 1, Semester 2)'),
    )

    name = models.CharField(max_length=20, unique=True)  # Example: "2024/2025"
    start_date = models.DateField()
    end_date = models.DateField()
    structure = models.CharField(max_length=10, choices=TERM_STRUCTURE_CHOICES, default='terms')
    is_active = models.BooleanField(default=False)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        ordering = ['-start_date']
        db_table = 'academic_year'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        with transaction.atomic():
            # Ensure only one year is active
            if self.is_active:
                AcademicYear.objects.filter(is_active=True).exclude(id=self.id).update(is_active=False)

            # If this is a new AcademicYear, create terms/semesters
            is_new = self.pk is None
            super().save(*args, **kwargs)

            if is_new:
                self.create_default_terms()

    def clean(self):
        if self.start_date >= self.end_date:
            raise ValidationError("End date must be after start date.")

    def create_default_terms(self):
        """Create predefined terms or semesters based on structure."""
        if self.structure == 'terms':
            terms = [
                ("Term 1", self.start_date, self.calculate_term_end(self.start_date, 1)),
                ("Term 2", self.calculate_term_start(self.start_date, 2), self.calculate_term_end(self.start_date, 2)),
                ("Term 3", self.calculate_term_start(self.start_date, 3), self.end_date),
            ]
        else:  # semesters
            terms = [
                ("Semester 1", self.start_date, self.calculate_term_end(self.start_date, 1, is_semester=True)),
                ("Semester 2", self.calculate_term_start(self.start_date, 2, is_semester=True), self.end_date),
            ]

        for name, start, end in terms:
            AcademicTerm.objects.create(
                academic_year=self,
                name=name,
                start_date=start,
                end_date=end,
                is_active=(name == ("Term 1" if self.structure == 'terms' else "Semester 1"))
            )

        self.activate()

    def calculate_term_start(self, year_start, term_number, is_semester=False):
        """Calculate start date for a term/semester."""
        months_per = 4 if not is_semester else 6  # 4 months per term, 6 per semester
        from datetime import timedelta
        days = (term_number - 1) * months_per * 30  # Rough approximation
        return year_start + timedelta(days=days)

    def calculate_term_end(self, year_start, term_number, is_semester=False):
        """Calculate end date for a term/semester."""
        months_per = 4 if not is_semester else 6
        from datetime import timedelta
        days = term_number * months_per * 30 - 1
        return year_start + timedelta(days=days)

    def activate(self):
        """Activate this year and update system config."""
        with transaction.atomic():
            AcademicYear.objects.filter(is_active=True).exclude(id=self.id).update(is_active=False)
            self.is_active = True
            self.save()
            config = SystemConfiguration.get_or_create()  # Assumes get_or_create from earlier
            config.current_session = self
            config.current_term = self.terms.filter(is_active=True).first() or self.terms.first()
            config.save()



class AcademicTerm(models.Model):
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name="terms")
    name = models.CharField(max_length=50)  # Example: "Term 1", "Semester 1"
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)

    class Meta:
        unique_together = ('academic_year', 'name')
        db_table = 'academic_terms'

    def __str__(self):
        return f"{self.name} - {self.academic_year.name}"

    def save(self, *args, **kwargs):
        self.full_clean()  # Ensure validation runs
        with transaction.atomic():
            if self.is_active:
                AcademicTerm.objects.filter(academic_year=self.academic_year, is_active=True).exclude(id=self.id).update(is_active=False)
            super().save(*args, **kwargs)

    def clean(self):
        # Validate term dates within session
        if self.start_date < self.academic_year.start_date or self.end_date > self.academic_year.end_date:
            raise ValidationError("Term dates must be within the academic year dates.")
        if self.start_date >= self.end_date:
            raise ValidationError("End date must be after start date.")

    def activate(self):
        """Activate this term and update system config if applicable."""
        with transaction.atomic():
            AcademicTerm.objects.filter(academic_year=self.academic_year, is_active=True).exclude(id=self.id).update(is_active=False)
            self.is_active = True
            self.save()
            config = SystemConfiguration.get_or_create()
            if config.current_session == self.academic_year:
                config.current_term = self
                config.save()
