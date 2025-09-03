from django.urls import path
from .views.paymentFeature import PaymentFeatureView
from .views.payment import PaymentView, payment_information

app_name = 'payments'
urlpatterns = [
    path('payment-feature/', PaymentFeatureView.as_view(), name='payment-feature'),
    path('payment/pay', PaymentView.as_view(), name='pay'),
    path('payment/get_student_info',payment_information, name='get_info'),
]