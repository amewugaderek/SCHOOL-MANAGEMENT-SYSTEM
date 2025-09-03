from django.db import models
from django.utils.text import slugify


class GradeType(models.Model):
    name = models.CharField(max_length=50, unique=True)
    weight = models.IntegerField(default=0)
    
    def __str__(self):
        return f'{self.name} - {self.weight}'
    
    class Meta:
        db_table = "grade_type"

class GradeScale(models.Model):
    GRADE_CHOICES = [
        ('A+', 'A+'),
        ('A', 'A'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B', 'B'),
        ('B-', 'B-'),
        ('C+', 'C+'),
        ('C', 'C'),
        ('C-', 'C-'),
        ('D+', 'D+'),
        ('D', 'D'),
        ('D-', 'D-'),
        ('F', 'F'),

    ]
    letter = models.CharField(max_length=3, choices=GRADE_CHOICES, unique=True)
    min_percentage = models.IntegerField(default=0)
    max_percentage = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-min_percentage']
        db_table = "grade_scale"
    
    def __str__(self):
        return f"{self.letter} ({self.min_percentage}-{self.max_percentage})"
