# school/models.py
from django.db import models
from authentication.models import User
from account.models.Student import Student
from school.models import GradeClass, AcademicYear, AcademicTerm
class AttendanceRecord(models.Model):
    """Stores attendance records for students in a class for a specific date."""
    
    class_name = models.ForeignKey(
        GradeClass,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        help_text="Class for which attendance is recorded",
    )
    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        help_text="Academic year for which attendance is recorded",
    )
    academic_term = models.ForeignKey(
        AcademicTerm,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        help_text="Academic term for which attendance is recorded",
    )
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        help_text="Student whose attendance is recorded",
    )
    date = models.DateField(help_text="Date of attendance")
    status = models.CharField(
        max_length=20,
        choices=[
            ('PRESENT', 'Present'),
            ('ABSENT', 'Absent'),
            ('EXCUSED', 'Excused'),
        ],
        default='PRESENT',
        help_text="Attendance status",
    )
    recorded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='recorded_attendances',
        help_text="Teacher who recorded the attendance",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'attendance_records'
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'
        default_related_name = 'attendance_records'
        unique_together = ('class_name', 'student', 'date', 'academic_year', 'academic_term')
        indexes = [
            models.Index(fields=['class_name', 'student', 'date']),
            models.Index(fields=['academic_year', 'academic_term']),
        ]
        ordering = ['-date', 'class_name', 'student']
        constraints = [
            models.UniqueConstraint(
                fields=['class_name', 'student', 'date', 'academic_year', 'academic_term'],
                name='unique_attendance_record'
            )
        ]

    def __str__(self):
        return f"{self.student.full_name} - {self.class_name} - {self.date} - {self.status}"