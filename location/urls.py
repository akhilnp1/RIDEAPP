from django.urls import path
from .views import *

urlpatterns = [
    path('autocomplete', autocomplete),
    path('geocode', geocode_view),
    path('reverse-geocode', reverse_geocode_view),
    path('distance-matrix', distance_matrix_view),
]
