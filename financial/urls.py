from django.urls import path

from financial.views.FeeStructure import *
from financial.views.FeeType import FeeTypeListView
from financial.views.studentFees import StudentFeeView, StudentFeeAssignmentView

app_name = 'financial'
urlpatterns = [
    path('fee_type', FeeTypeListView.as_view(), name='fee_type'),
    path('fee-structures/', FeeStructureListView.as_view(), name='fee_structure'),
    path('fee-structures/remove-grade-level/<int:fee_id>/<int:grade_id>/', remove_grade_level,
         name='remove_grade_level'),


    # Fees
    path('fees-information/', StudentFeeView.as_view(), name='student-fees'),

    path('fees-assignment/', StudentFeeAssignmentView.as_view(), name='student-fee-assignment'),


]
