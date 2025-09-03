from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from account.models import Student
import logging

logger = logging.getLogger(__name__)
#
# class PaymentInformationAPIView(APIView):
#     """
#     API view to fetch StudentFee records for a student via POST request.
#     Expects student_id in the request body.
#     Returns serialized StudentFee data using to_json method.
#     """
#     def post(self, request):
#         # Validate input
#         serializer = StudentFeeRequestSerializer(data=request.data)
#         if not serializer.is_valid():
#             logger.warning(f"Invalid request data by user {request.user.username}: {serializer.errors}")
#             return Response({
#                 'status': 'error',
#                 'message': serializer.errors.get('student_id', ['Invalid request data.'])[0]
#             }, status=status.HTTP_400_BAD_REQUEST)
#
#         student_id = serializer.validated_data['student_id']
#
#         try:
#             # Verify student exists
#             student = get_object_or_404(Student, id=student_id)
#
#             # Fetch StudentFee records
#             student_fees = StudentFee.objects.filter(student=student).select_related(
#                 'academic_term'
#             ).prefetch_related('fee_structure', 'payment')
#
#             if not student_fees.exists():
#                 logger.info(f"No fee records found for student ID {student_id} by user {request.user.username}")
#                 response_data = {
#                     'status': 'success',
#                     'message': 'No fee records found for this student.',
#                     'data': []
#                 }
#                 response_serializer = StudentFeeResponseSerializer(response_data)
#                 return Response(response_serializer.data, status=status.HTTP_200_OK)
#
#             # Serialize using to_json
#             fee_data = [fee.to_json() for fee in student_fees]
#
#             logger.info(f"Retrieved {len(fee_data)} fee records for student ID {student_id} by user {request.user.username}")
#             response_data = {
#                 'status': 'success',
#                 'message': 'Fee records retrieved successfully.',
#                 'data': fee_data
#             }
#             response_serializer = StudentFeeResponseSerializer(response_data)
#             return Response(response_serializer.data, status=status.HTTP_200_OK)
#
#         except Exception as e:
#             logger.error(f"Error fetching fee information for student_id {student_id}: {str(e)}", exc_info=True)
#             response_data = {
#                 'status': 'error',
#                 'message': 'An unexpected error occurred.'
#             }
#             response_serializer = StudentFeeResponseSerializer(response_data)
#             return Response(response_serializer.data, status=status.HTTP_500_INTERNAL_SERVER_ERROR)