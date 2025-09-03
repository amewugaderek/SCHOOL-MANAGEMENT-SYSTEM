from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.core.exceptions import ObjectDoesNotExist
import logging
import json

from authentication.models import User
from config.utils import logger
from school.models import GradeClassSubject


class AssignTeacherAPIView(APIView):
    """
    post:
    Assigns a teacher to a subject in a specific class.

    Expected JSON body:
    {
        "subject_id": <int>,
        "teacher_id": <int>,
        "gradeClass_id": <int>
    }

    Returns a success message if the assignment is successful.
    """

    permission_classes = [IsAuthenticated]  # Optional, remove if not using auth

    def post(self, request):
        try:
            data = request.data
            subject_id = data.get('subject_id')
            teacher_id = data.get('teacher_id')
            grade_class_id = data.get('gradeClass_id')

            logger.debug(f"Received data: subject_id={subject_id}, teacher_id={teacher_id}, grade_class_id={grade_class_id}")

            if not all([subject_id, teacher_id, grade_class_id]):
                missing_fields = [field for field, value in {
                    'subject_id': subject_id,
                    'teacher_id': teacher_id,
                    'grade_class_id': grade_class_id
                }.items() if not value]
                error_message = f"Missing data: {', '.join(missing_fields)}"
                logger.warning(error_message)
                return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)

            class_subject = get_object_or_404(GradeClassSubject, id=subject_id, grade_class_id=grade_class_id)
            teacher = get_object_or_404(User, id=teacher_id)

            class_subject.subject_teacher = teacher
            class_subject.save()

            logger.info(
                f"Teacher {teacher.get_full_name()} assigned to subject {class_subject.subject.name} "
                f"in class {class_subject.grade_class.class_name}."
            )

            return Response({'message': 'Teacher assigned successfully'}, status=status.HTTP_200_OK)

        except ObjectDoesNotExist as e:
            logger.error(f"Error: {str(e)}")
            return Response({'error': 'ClassSubject or Teacher not found.'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            return Response({'error': 'An error occurred while assigning the teacher.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
