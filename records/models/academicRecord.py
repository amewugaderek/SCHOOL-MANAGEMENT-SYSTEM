

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from account.models import Student
from school.models.AcademicYear import AcademicYear, AcademicTerm
from school.models.GradeClass import GradeClass
from school.models.Subject import Subject
from django.core.exceptions import ValidationError


class AcademicRecord(models.Model):
    GRADE_CHOICES = [
        ('A+', 'A+ (90-100)'),
        ('A', 'A (80-89)'),
        ('B+', 'B+ (75-79)'),
        ('B', 'B (70-74)'),
        ('C+', 'C+ (65-69)'),
        ('C', 'C (60-64)'),
        ('D+', 'D+ (55-59)'),
        ('D', 'D (50-54)'),
        ('E', 'E (35-49)'),
        ('F', 'F (0-34)'),
    ]
    
    academicYear = models.ForeignKey(
        AcademicYear, 
        on_delete=models.PROTECT, 
        related_name='academic_records',
        null=True,


    )
    term = models.ForeignKey(AcademicTerm, on_delete=models.PROTECT, related_name='academic_records')

    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name='academic_records')
    grade_class = models.ForeignKey(GradeClass, on_delete=models.PROTECT, related_name='academic_records')
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name='academic_records')

    # Individual score components with validation
    class_exercise = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        help_text="Score out of 20"
    )
    homework = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        help_text="Score out of 10"
    )
    practical = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(15)],
        help_text="Score out of 15"
    )
    class_test = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(15)],
        help_text="Score out of 15"
    )
    participation = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        help_text="Score out of 10"
    )
    examination = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(30)],
        help_text="Score out of 30"
    )

    # Calculated fields
    total_score = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        editable=False, 
        default=0,
        help_text="Automatically calculated total score"
    )
    percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        editable=False, 
        default=0,
        help_text="Percentage score"
    )
    grade = models.CharField(
        max_length=2, 
        choices=GRADE_CHOICES,
        blank=True,
        editable=False
    )
    remarks = models.CharField(
        max_length=100,
        blank=True,
        editable=False
    )
    position_in_class = models.PositiveIntegerField(
        null=True,
        blank=True,
        editable=False,
        help_text="Student's position in class for this subject"
    )
    date_created = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academic_record'
        unique_together = ('student', 'grade_class', 'subject', 'term')
        ordering = ['student__last_name', 'student__first_name', 'subject']
        verbose_name = 'Academic Record'
        verbose_name_plural = 'Academic Records'
        indexes = [
            models.Index(fields=['student', 'subject', 'term']),
            models.Index(fields=['grade_class', 'subject', 'term']),
        ]

    def calculate_total_score(self):
        """Calculate total score based on component scores"""
        return sum([
            self.class_exercise,
            self.homework,
            self.practical,
            self.class_test,
            self.participation,
            self.examination
        ])

    def calculate_percentage(self):
        """Calculate percentage score (assuming total possible is 100)"""
        return (self.total_score / 100) * 100

    def assign_grade_and_remarks(self):
        """Assign grade and remarks based on percentage score"""
        percentage = self.percentage
        
        if percentage >= 90:
            self.grade = 'A+'
            self.remarks = 'Excellent'
        elif percentage >= 80:
            self.grade = 'A'
            self.remarks = 'Very Good'
        elif percentage >= 75:
            self.grade = 'B+'
            self.remarks = 'Good'
        elif percentage >= 70:
            self.grade = 'B'
            self.remarks = 'Good'
        elif percentage >= 65:
            self.grade = 'C+'
            self.remarks = 'Credit'
        elif percentage >= 60:
            self.grade = 'C'
            self.remarks = 'Credit'
        elif percentage >= 55:
            self.grade = 'D+'
            self.remarks = 'Pass'
        elif percentage >= 50:
            self.grade = 'D'
            self.remarks = 'Pass'
        elif percentage >= 35:
            self.grade = 'E'
            self.remarks = 'Weak Pass'
        else:
            self.grade = 'F'
            self.remarks = 'Fail'

    def calculate_position_in_class(self):
        """Calculate student's position in class for this subject"""
        records = AcademicRecord.objects.filter(
            grade_class=self.grade_class,
            subject=self.subject,
            term=self.term
        ).order_by('-total_score')
        
        scores = [r.total_score for r in records]
        try:
            return scores.index(self.total_score) + 1
        except ValueError:
            return None

    def clean(self):
        """Validate the model before saving"""
        super().clean()
        
        # Ensure student is in the grade_class they're being recorded for
        if self.student not in self.grade_class.student.all():
            raise ValidationError(
                f"{self.student} is not enrolled in {self.grade_class}"
            )
            
        # Ensure subject is appropriate for the grade level
        if self.subject.department and self.subject.department != self.grade_class.department:
            raise ValidationError(
                f"{self.subject} is not offered in {self.grade_class}"
            )

    def save(self, *args, **kwargs):
        """Override save to calculate fields before saving"""
        self.total_score = self.calculate_total_score()
        self.percentage = self.calculate_percentage()
        self.assign_grade_and_remarks()
        
        # Only calculate position if this is a new record
        if not self.pk:
            self.position_in_class = self.calculate_position_in_class()
            
        super().save(*args, **kwargs)
        
        # Update positions for all records in this class/subject/term
        if self.pk:
            self.update_class_positions()

    def update_class_positions(self):
        """Update positions for all records in this class/subject/term"""
        records = AcademicRecord.objects.filter(
            grade_class=self.grade_class,
            subject=self.subject,
            term=self.term
        ).order_by('-total_score')
        
        for index, record in enumerate(records):
            if record.position_in_class != index + 1:
                record.position_in_class = index + 1
                record.save(update_fields=['position_in_class'])

    def __str__(self):
        return f"{self.student} - {self.subject} ({self.term}): {self.grade}"

    @property
    def component_scores(self):
        """Return a dictionary of all component scores"""
        return {
            'class_exercise': self.class_exercise,
            'homework': self.homework,
            'practical': self.practical,
            'class_test': self.class_test,
            'participation': self.participation,
            'examination': self.examination,
        }

    @classmethod
    def get_class_report(cls, grade_class, subject, term):
        """Generate a report for entire class"""
        return cls.objects.filter(
            grade_class=grade_class,
            subject=subject,
            term=term
        ).select_related('student').order_by('-total_score')