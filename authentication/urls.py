from authentication.views.auth import LoginView, LogoutView,CustomPasswordChangeView, FirstPasswordChangeView
from authentication.views.account import UserProfileView, EditProfileView
from django.urls import path

app_name = 'authentication'
urlpatterns = [
    path('', LoginView.as_view(), name='login'),
    path('force/password-change', FirstPasswordChangeView.as_view(), name="first-password-change"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path('change-password/', CustomPasswordChangeView.as_view(), name='change_password'),
    path('change-password-done/', CustomPasswordChangeView.as_view(), name='password_change_done'),
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('profile/edit/', EditProfileView.as_view(), name='edit_profile'),
]