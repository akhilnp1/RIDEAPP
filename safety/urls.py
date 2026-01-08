from django.urls import path
from .views import (
    sos,
    share_live_location,
    emergency_contacts,
    add_contact,
    remove_contact,
)

urlpatterns = [
    path('sos', sos),
    path('share-live-location', share_live_location),
    path('emergency-contacts', emergency_contacts),
    path('add-contact', add_contact),
    path('remove-contact', remove_contact),
]
