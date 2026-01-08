from django.urls import path
from .views import register_device, notification_list, mark_read

urlpatterns = [
    path('register-device', register_device),
    path('list', notification_list),
    path('mark-read', mark_read),
]
