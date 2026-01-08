from django.urls import path
from .views import send_message, get_messages, initiate_call

urlpatterns = [
    path('send', send_message),
    path('messages/<int:ride_id>', get_messages),
    path('call/initiate', initiate_call),
]
