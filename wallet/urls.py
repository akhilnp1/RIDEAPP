from django.urls import path
from .views import *

urlpatterns = [
    path('balance', wallet_balance),
    path('add-money', add_money),
    path('history', wallet_history),
]
