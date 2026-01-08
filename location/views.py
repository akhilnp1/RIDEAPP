from rest_framework.decorators import api_view
from rest_framework.response import Response
from .services.mapbox import *
from location.geo import get_nearby_drivers
from .utils import distance_matrix
from rest_framework.decorators import api_view
from rest_framework.response import Response




@api_view(['GET'])
def autocomplete(request):
    query = request.GET.get('q')
    if not query:
        return Response({"error": "q parameter required"}, status=400)

    data = autocomplete_place(query)
    suggestions = [
        {
            "name": f["place_name"],
            "coordinates": f["center"]
        }
        for f in data.get("features", [])
    ]

    return Response(suggestions)


@api_view(['GET'])
def geocode_view(request):
    place = request.GET.get('place')
    if not place:
        return Response({"error": "place required"}, status=400)

    data = geocode(place)
    feature = data["features"][0]

    return Response({
        "place": feature["place_name"],
        "lat": feature["center"][1],
        "lng": feature["center"][0]
    })


@api_view(['GET'])
def reverse_geocode_view(request):
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')

    if not lat or not lng:
        return Response({"error": "lat & lng required"}, status=400)

    data = reverse_geocode(lat, lng)
    feature = data["features"][0]

    return Response({
        "address": feature["place_name"]
    })


@api_view(['GET'])
def distance_matrix_view(request):
    origin = request.GET.get('origin')       # lng,lat
    destination = request.GET.get('destination')

    if not origin or not destination:
        return Response(
            {"error": "origin & destination required"},
            status=400
        )

    data = distance_matrix(origin, destination)

    try:
        # Matrix API response structure
        distance_km = data["distances"][0][1]
        duration_sec = data["durations"][0][1]

        return Response({
            "distance_meters": round(distance_km * 1000, 2),
            "duration_seconds": round(duration_sec, 2)
        })

    except (KeyError, IndexError, TypeError):
        return Response(
            {
                "error": "Invalid matrix response",
                "mapbox_response": data
            },
            status=400
        )


@api_view(['GET'])
def nearby_drivers(request):
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')

    if not lat or not lng:
        return Response({"error": "lat & lng required"}, status=400)

    drivers = get_nearby_drivers(lat, lng)
    return Response({"drivers": drivers})
