from django.urls import path
from .views import (
    app_version,
    banners,
    currencies,
    languages,
    ride_types,
)

urlpatterns = [
    path('app-version', app_version),
    path('banners', banners),
    path('currencies', currencies),
    path('languages', languages),
    path('ride-types', ride_types),
]
