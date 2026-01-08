from django.urls import path
from .views import admin_tickets, update_ticket_status

urlpatterns = [
    path("tickets", admin_tickets),
    path("ticket/update-status", update_ticket_status),
]
