from django.db import models

from account.models import Student
from authentication.models import User
from records.models.grade import GradeType, GradeScale
from school.models import GradeClassSubject, AcademicYear, AcademicTerm
from school.models.SystemConfiguration import SystemConfiguration


class StudentGrade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='grades')
    subject_teacher = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,

        help_text="The teacher assigned to this subject."
    )
    grade_class_subject = models.ForeignKey(GradeClassSubject, on_delete=models.CASCADE, related_name='grades')
    grade_type = models.ForeignKey(GradeType, on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.CASCADE)
    score = models.FloatField()
    max_score = models.FloatField(default=100)
    letter_grade = models.ForeignKey(GradeScale, on_delete=models.SET_NULL, null=True, blank=True)
    comments = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def percentage(self):
        try:
            if self.max_score:
                return (self.score / self.max_score) * 100
        except Exception:
            pass
        return 0

    def save(self, *args, **kwargs):
        if self.score is not None and self.max_score:
            percentage = (self.score / self.max_score) * 100
            self.letter_grade = GradeScale.objects.filter(
                min_percentage__lte=percentage,
                max_percentage__gte=percentage
            ).first()

            # Set academic_year and academic_term only on creation
            if not self.pk:  # Only for new instances
                system_config = SystemConfiguration.load()
                if not system_config.current_session or not system_config.current_term:
                    raise ValueError("Active academic year or term not configured.")
                self.academic_year = system_config.current_session
                self.academic_term = system_config.current_term
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student} - {self.grade_class_subject} - {self.grade_type} - {self.score}"