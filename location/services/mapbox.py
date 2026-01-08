import requests
from django.conf import settings

BASE_URL = "https://api.mapbox.com"

def autocomplete_place(query):
    url = f"{BASE_URL}/geocoding/v5/mapbox.places/{query}.json"
    params = {
        "access_token": settings.MAPBOX_ACCESS_TOKEN,
        "autocomplete": True,
        "limit": 5
    }
    return requests.get(url, params=params).json()

def geocode(place):
    url = f"{BASE_URL}/geocoding/v5/mapbox.places/{place}.json"
    params = {
        "access_token": settings.MAPBOX_ACCESS_TOKEN,
        "limit": 1
    }
    return requests.get(url, params=params).json()

def reverse_geocode(lat, lng):
    url = f"{BASE_URL}/geocoding/v5/mapbox.places/{lng},{lat}.json"
    params = {
        "access_token": settings.MAPBOX_ACCESS_TOKEN,
        "limit": 1
    }
    return requests.get(url, params=params).json()

def distance_matrix(origin, destination):
    url = f"{BASE_URL}/directions-matrix/v1/mapbox/driving/{origin};{destination}"
    params = {
        "access_token": settings.MAPBOX_ACCESS_TOKEN
    }
    return requests.get(url, params=params).json()
