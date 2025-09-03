from django.db import IntegrityError
from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from account.models import Student
from config.utils import logger
from financial.models import FeeStructure
from financial.models.StudentFee import StudentFee


# @receiver(m2m_changed, sender=FeeStructure.grade_level.through)
# def populate_student_fees(sender, instance, action, **kwargs):
#     if action == "post_add":
#         logger.info('Populating student fees (M2M)...')
#
#         for grade in instance.grade_level.all():
#             students = Student.objects.filter(grade_level=grade, is_admitted=True)
#             logger.info(f'Found {students.count()} students in grade: {grade.class_name}')
#
#             for student in students:
#                 exists = StudentFee.objects.filter(student=student, fee_structure=instance).exists()
#                 if not exists:
#                     # Step 1: create the object
#                     student_fee = StudentFee.objects.create(
#                         student=student,
#                         auto_created=True
#                     )
#                     # Step 2: add the M2M relation
#                     student_fee.fee_structure.add(instance)
#
#         logger.info("Finished populating student fees.")
