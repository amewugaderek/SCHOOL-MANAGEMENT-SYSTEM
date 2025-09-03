
from django.urls import path, re_path
from records.views.academic_records import AcademicRecordsView
from records.views.attendance import *
from records.views.grade import GradeSettingsView,StudentReportView, ReportsView, GradeEntryView, BulkGradeEntryView, GradeSubmitView,download_grade_template,GradeHistoryView, GradeManage
app_name = 'records'
urlpatterns = [
    path('academics/', AcademicRecordsView.as_view(), name='academics'),
    # attendance records
    path('attendance/history', AttendanceRecordsView.as_view(), name='attendance-records'),
    path('attendance/mark', MarkAttendanceView.as_view(), name='mark-attendance'),

    
    path('grades/setting/', GradeSettingsView.as_view(), name='grade-setting'),
    path('grades/report/', ReportsView.as_view(), name='grade-report'),
    path('grades/entry/', GradeEntryView.as_view(), name='grade-entry'),
    path('grades/submit/', GradeSubmitView.as_view(), name='grade-submit'),
    path('grades/student/report/', StudentReportView.as_view(), name='grade-report-student'),



    path('grades/bulk-entry/', BulkGradeEntryView.as_view(), name='grade-bulk-entry'),
    path('grades/download-template/', download_grade_template, name='download_grade_template'),
    path('grades/history/', GradeHistoryView.as_view(), name='grade-history'),
    path('grade/student/manage/', GradeManage.as_view(), name='grade-manage'),

]
