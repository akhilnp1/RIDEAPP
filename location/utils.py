import requests
from django.conf import settings

def distance_matrix(origin, destination):
    """
    Mapbox Matrix API
    origin & destination format: 'lng,lat'
    """
    url = "https://api.mapbox.com/directions-matrix/v1/mapbox/driving"

    coordinates = f"{origin};{destination}"

    params = {
        "access_token": settings.MAPBOX_TOKEN,
        "annotations": "distance,duration"
    }

    response = requests.get(f"{url}/{coordinates}", params=params)
    return response.json()
