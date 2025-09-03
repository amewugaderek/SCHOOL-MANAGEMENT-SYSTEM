from django.urls import path
from api.views.index import APIStatusView
from api.views.gradeClass import *

app_name= 'api'
urlpatterns = [
    path('status/', APIStatusView.as_view(), name='api-status'),



    # Grade Class URLs
    path('assign-teacher/', AssignTeacherAPIView.as_view(), name='grade-class-assign-teacher'),

]
