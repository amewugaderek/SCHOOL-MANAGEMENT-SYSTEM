from django.db import models
from django.utils.text import slugify

from account.models.Student import Student
from authentication.models import User


class GradeChoices (models.TextChoices):
	# Pre-School
	CRECHE = 'CRECHE', 'Crèche'
	KG_1 = 'KG_1', 'Kindergarten 1'
	KG_2 = 'KG_2', 'Kindergarten 2'
	
	# Primary (Basic 1-6)
	BASIC_1 = 'BASIC_1', 'Basic 1'
	BASIC_2 = 'BASIC_2', 'Basic 2'
	BASIC_3 = 'BASIC_3', 'Basic 3'
	BASIC_4 = 'BASIC_4', 'Basic 4'
	BASIC_5 = 'BASIC_5', 'Basic 5'
	BASIC_6 = 'BASIC_6', 'Basic 6'
	
	# JHS (Basic 7-9)
	BASIC_7 = 'BASIC_7', 'Basic 7 (JHS 1)'
	BASIC_8 = 'BASIC_8', 'Basic 8 (JHS 2)'
	BASIC_9 = 'BASIC_9', 'Basic 9 (JHS 3)'
	
	# SHS
	SHS_1 = 'SHS_1', 'SHS 1'
	SHS_2 = 'SHS_2', 'SHS 2'
	SHS_3 = 'SHS_3', 'SHS 3'
	
	# Helper methods
	@classmethod
	def get_grade_group (cls, grade):
		"""Returns the educational level group (Pre-School, Primary, JHS, SHS)."""
		if grade in [cls.CRECHE, cls.KG_1, cls.KG_2]:
			return 'PRE_SCHOOL'
		elif grade in [cls.BASIC_1, cls.BASIC_2, cls.BASIC_3, cls.BASIC_4, cls.BASIC_5, cls.BASIC_6]:
			return 'PRIMARY'
		elif grade in [cls.BASIC_7, cls.BASIC_8, cls.BASIC_9]:
			return 'JHS'
		elif grade in [cls.SHS_1, cls.SHS_2, cls.SHS_3]:
			return 'SHS'
		return 'OTHER'


class GradeClass (models.Model):
	"""Represents a class within a grade level."""
	
	class_name = models.CharField (max_length=255, unique=True, help_text="Name of the class")
	grade = models.CharField (
		max_length=50,
		choices=GradeChoices.choices,
		default=GradeChoices.CRECHE,
		help_text="Grade level for the class",
	)
	class_teacher = models.ForeignKey (
		User,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name="taught_classes",
		help_text="Assigned class teacher",
	)
	student = models.ManyToManyField (
		Student,
		blank=True,
		related_name="enrolled_classes",
		help_text="Students enrolled in this class",
	)
	enrollment_date = models.DateField (null=True, blank=True, help_text="Date of enrollment")
	
	slug = models.SlugField (unique=True, blank=True, help_text="Auto-generated slug for the class")
	
	class Meta:
		ordering = ["grade", "class_name"]  # Sort by grade and class name
		default_related_name = 'grade_classes'
		constraints = [
			models.UniqueConstraint (fields=["grade", "class_name"], name="unique_grade_class")
		]
	
	def __str__ (self):
		return f"{self.grade} - {self.class_name}"
	
	def save (self, *args, **kwargs):
		"""Auto-generate a unique slug before saving."""
		if not self.slug:
			base_slug = slugify (f"{self.grade}-{self.class_name}")
			self.slug = self._generate_unique_slug (base_slug)
		super ().save (*args, **kwargs)
	
	def _generate_unique_slug (self, base_slug):
		"""Ensures slug uniqueness by appending numbers if necessary."""
		slug = base_slug
		counter = 1
		while GradeClass.objects.filter (slug=slug).exists ():
			slug = f"{base_slug}-{counter}"
			counter += 1
		return slug
