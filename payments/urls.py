from django.urls import path
from .views import *

urlpatterns = [
    path('methods', payment_methods),
    path('add-card', add_card),
    path('remove-card', remove_card),
    path('pay', pay_for_ride),
    path('invoice/<int:ride_id>', invoice),
]
