from django.urls import path
from account.views.staff import *
from account.views.student import *

app_name = 'profile'
urlpatterns = [
    path('staff/list', StaffListView.as_view(), name='staff-list'),
    path('staff/add-new', StaffAddView.as_view(), name="staff-add"),
    path('staff/detail/<int:pk>', StaffDetailView.as_view(), name="staff-details"),
    path('staff/update/<int:pk>', StaffUpdateView.as_view(), name="staff-update"),
    path('staff/delete/<int:pk>', staff_delete, name="staff-delete"),
    path('staff/uplpad_photo', upload_profile_pic, name="upload_photo"),


    # student
    path('student/list', StudentListView.as_view(), name='student-list'),
    path('student/detail/<slug:slug>', StudentDetailView.as_view(), name='student-details'),
    path('student/enroll', enroll_student_in_class, name='student-enroll'),
]