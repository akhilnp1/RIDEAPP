from django.urls import path
from .views import *
from location.views import nearby_drivers
from .views import (
    driver_online,
    driver_offline,
    driver_update_location,
)


urlpatterns = [
    path('signup', driver_signup),
    path('verify-otp', driver_verify_otp),
    path('resend-otp', driver_resend_otp),
    path('login', driver_login),
    path('profile', driver_profile),
    path('profile/update', update_driver_profile),
    path('upload-documents', upload_documents),
    path('document-status', document_status),
]



urlpatterns += [
    path('nearby', nearby_drivers), 
]


urlpatterns += [
    path('online', driver_online),
    path('offline', driver_offline),
    path('update-location', driver_update_location),
]


urlpatterns += [
    path('ride-requests', driver_ride_requests),
    path('ride/accept', accept_ride),
    path('ride/reject', reject_ride),
    path('arrival', driver_arrival),
    path('start-trip', start_trip),
    path('end-trip', end_trip),
    path('cancel-trip', cancel_trip),
]


urlpatterns += [
    path('earnings/daily', driver_earnings_daily),
    path('earnings/weekly', driver_earnings_weekly),
    path('wallet/balance', driver_wallet_balance),
    path('wallet/history', driver_wallet_history),
    path('payout-request', driver_payout_request),
]
