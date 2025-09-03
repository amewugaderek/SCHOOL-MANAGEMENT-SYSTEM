from django.urls import path

from school.views.academicTerm import *
from school.views.academicYear import *
from school.views.admission import *
from school.views.config import SystemConfigView
from school.views.default import *
from school.views.department import *
from school.views.gradeClass import *
from school.views.index import *
from school.views.subject import *

app_name = 'school'
urlpatterns = [# system config
    path('config/', SystemConfigView.as_view(), name='system-config'),
    path('academic-years/', AcademicYearListView.as_view(), name='academic-years'),
    path('academic-terms/', AcademicTermListView.as_view(), name='academic-terms'),

    # path('academic-years/<slug:slug>/activate/', activate_academic_year, name='academic-year-activate'),
    path('academic-terms/<int:term_id>/activate/', activate_academic_term, name='academic-term-activate'),
    path('sessions/add/', SessionCreateView.as_view(), name='session-create'),
    # path('sessions/<int:pk>/edit/', SessionUpdateView.as_view(), name='session-update'),
    path('sessions/<int:pk>/activate/', activate_session, name='session-activate'),

    path("dashboard", IndexView.as_view(), name="index"),
    path("school-details", SchoolInfoTemplateView.as_view(), name="details"),

    # default views
    path("dashboard/class-teacher", ClassTeacherDashboardView.as_view(), name="class-teacher-dashboard"),
    path("dashboard/subject-teacher", SubjectTeacherDashboardView.as_view(), name="subject-teacher-dashboard"),

    path('academics/my-class', MyClassesView.as_view(), name='my-class'),
    path('academics/my-class/<slug:slug>/subject/<slug:subject_slug>/students/', SubjectStudentListView.as_view(),
        name='subject_student_list'), # department
    path("departments/", DepartmentListView.as_view(), name="department-list"),
    path("departments/create", DepartmentCreateView.as_view(), name="department-create"),
    path("departments/edit/<slug:slug>", DepartmentUpdateView.as_view(), name="department-update"),
    path('departments/delete/<int:pk>', department_delete, name='department-delete'),

    path('subjects/', SubjectListView.as_view(), name='subject-list'),
	
	path("my-class-details/", MyClassDetailView.as_view(), name='my-class-detail'),

    path('subjects/delete/<int:pk>/', subject_delete, name='subject-delete'),

    path("grade-classes/", GradeClassListView.as_view(), name="grade-class-list"),
    # path("grade-classes/new/", grade_class_create, name="grade-class-create"),
    # path("grade-classes/<int:pk>/edit/", grade_class_update, name="grade-class-update"),
    path('grade-classes/update/<slug:slug>/', GradeClassDetailView.as_view(), name='grade-class-detail'),
    path('grade-class/assign-subject-teacher', assign_teacher, name='grade-class-assign-teacher'),
    path('grade-classes/assign-subject', assign_subject, name='grade-class-assign-subject'),
    path('grade-classes/remove-subject', remove_subject, name='grade-class-remove-subject'),
    path('grade-classes/assign-class-teacher', assign_class_teacher, name='grade-class-assign-class-teacher'),
    # path("grade-classes/<int:pk>/delete/", grade_class_delete, name="grade-class-delete"),

    # Addmissions
    path('admission/list', AdmissionListView.as_view(), name='admission-list'),
    path('admission/create', student_admission, name='admission-apply'),
    path('registration/upload', upload_profile_pic, name='upload_profile_pic'),
    path('admission/details/<slug:slug>', AdmissionDetailView.as_view(), name='admission-details'),
    path('admission/approve', grant_admission, name='admission-approve'),
    path('admission/reject', reject_admission, name='admission-reject'),

]
