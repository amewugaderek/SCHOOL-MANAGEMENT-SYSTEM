from collections import namedtuple

from django.urls import path

from .views.contact import ContactInformation
from .views.index import HomePage
from .views.admission import *
from .views.about import *

app_name = 'website'
urlpatterns = [
 path('',HomePage.as_view(), name='home'),
 path('about/', AboutInformation.as_view(), name='about'),

 path('contact/', ContactInformation.as_view(), name='contact'),

 path('admission/information/', AdmissionInformation.as_view(), name='admission_information'),
]



