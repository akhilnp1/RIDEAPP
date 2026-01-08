from django.urls import path
from .views import *

urlpatterns = [
    path('signup', user_signup),
    path('login', user_login),
    path('verify-otp', user_verify_otp),
    path('resend-otp', user_resend_otp),
    path('profile', user_profile),
    path('profile/update', update_profile),
    path('update-photo', update_photo),
]



