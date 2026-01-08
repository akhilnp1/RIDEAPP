from django.urls import path
from .views import ride_estimate, ride_create, ride_status,update_location,ride_live,driver_location,cancel_ride,fare_details

urlpatterns = [
    path('estimate', ride_estimate),
    path('create', ride_create),          # ✅ FIXED
    path('status/<int:ride_id>', ride_status),
]

urlpatterns += [
    path('update-location', update_location),
    path('live/<int:ride_id>', ride_live),
    path('driver-location/<int:ride_id>', driver_location),
]


urlpatterns += [
    path('cancel', cancel_ride),
    path('fare-details/<int:ride_id>', fare_details),
]

from .views import (
    user_ride_history,
    user_ride_details,
    driver_ride_history,
    driver_ride_details,
)

urlpatterns += [
    path('user/history', user_ride_history),
    path('user/details/<int:ride_id>', user_ride_details),

    path('driver/history', driver_ride_history),
    path('driver/details/<int:ride_id>', driver_ride_details),
]
