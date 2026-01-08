from rest_framework.decorators import api_view,permission_classes
from rest_framework.response import Response
from .models import Ride
from location.geo import get_nearby_drivers

from rest_framework.permissions import IsAuthenticated
from .serializers import *
from .redis_service import set_driver_location, get_driver_location
from drivers.models import Driver




from .serializers import UserRideHistorySerializer, DriverRideHistorySerializer




@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ride_estimate(request):
    serializer = RideEstimateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    distance = serializer.validated_data['distance_km']

    BASE_FARE = 50
    PER_KM_RATE = 12

    estimated_fare = BASE_FARE + (distance * PER_KM_RATE)

    return Response({
        "distance_km": distance,
        "estimated_fare": round(estimated_fare, 2)
    })

from math import radians, sin, cos, sqrt, atan2


def calculate_distance_km(lat1, lng1, lat2, lng2):
    R = 6371  # Earth radius in KM

    dlat = radians(lat2 - lat1)
    dlng = radians(lng2 - lng1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng / 2) ** 2
    )
    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return R * c


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ride_create(request):
    serializer = RideCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data

    distance = calculate_distance_km(
        data['pickup_lat'],
        data['pickup_lng'],
        data['drop_lat'],
        data['drop_lng']
    )

    BASE_FARE = 50
    PER_KM_RATE = 12
    estimated_fare = round(BASE_FARE + (distance * PER_KM_RATE), 2)

    ride = Ride.objects.create(
        user=request.user,
        pickup_lat=data['pickup_lat'],
        pickup_lng=data['pickup_lng'],
        drop_lat=data['drop_lat'],
        drop_lng=data['drop_lng'],
        estimated_fare=estimated_fare,
        status='SEARCHING'
    )

    return Response({
        "ride_id": ride.id,
        "status": ride.status,
        "estimated_fare": ride.estimated_fare
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ride_status(request, ride_id):
    ride = Ride.objects.get(id=ride_id, user=request.user)

    return Response({
        "ride_id": ride.id,
        "status": ride.status,
        "driver_assigned": ride.driver.id if ride.driver else None
    })



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_location(request):
    ride_id = request.data.get('ride_id')
    lat = request.data.get('lat')
    lng = request.data.get('lng')

    if not ride_id or lat is None or lng is None:
        return Response(
            {"error": "ride_id, lat, lng required"},
            status=400
        )

    try:
        driver = Driver.objects.get(user=request.user)
    except Driver.DoesNotExist:
        return Response(
            {"error": "Only drivers can update location"},
            status=403
        )

    set_driver_location(ride_id, lat, lng)

    return Response({"message": "Location updated"})



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ride_live(request, ride_id):
    from .models import Ride

    ride = Ride.objects.get(id=ride_id, user=request.user)
    location = get_driver_location(ride_id)

    return Response({
        "ride_id": ride.id,
        "status": ride.status,
        "driver_location": location
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_location(request, ride_id):
    location = get_driver_location(ride_id)

    if not location:
        return Response({"message": "Location not available"}, status=404)

    return Response(location)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_ride(request):
    serializer = RideCancelSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    ride_id = serializer.validated_data['ride_id']

    try:
        ride = Ride.objects.get(id=ride_id)
    except Ride.DoesNotExist:
        return Response({"error": "Ride not found"}, status=404)

    # Ownership check
    if ride.user != request.user:
        return Response({"error": "Not authorized"}, status=403)

    # Status validation
    if ride.status not in ['SEARCHING', 'ACCEPTED']:
        return Response(
            {"error": f"Cannot cancel ride in {ride.status} state"},
            status=400
        )

    ride.status = 'CANCELLED'
    ride.save()

    return Response({
        "ride_id": ride.id,
        "status": ride.status,
        "message": "Ride cancelled successfully"
    })



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def fare_details(request, ride_id):
    try:
        ride = Ride.objects.get(id=ride_id)
    except Ride.DoesNotExist:
        return Response({"error": "Ride not found"}, status=404)

    # Ownership check
    if ride.user != request.user:
        return Response({"error": "Not authorized"}, status=403)

    return Response({
        "ride_id": ride.id,
        "status": ride.status,
        "estimated_fare": ride.estimated_fare,
        "final_fare": ride.final_fare
    })

    # _______________________________ rides history

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_ride_history(request):
    rides = Ride.objects.filter(user=request.user).order_by('-created_at')
    serializer = UserRideHistorySerializer(rides, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_ride_details(request, ride_id):
    try:
        ride = Ride.objects.get(id=ride_id, user=request.user)
    except Ride.DoesNotExist:
        return Response({"error": "Ride not found"}, status=404)

    serializer = UserRideHistorySerializer(ride)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_ride_history(request):
    try:
        driver = Driver.objects.get(user=request.user)
    except Driver.DoesNotExist:
        return Response({"error": "Driver not found"}, status=404)

    rides = Ride.objects.filter(driver=driver).order_by('-created_at')
    serializer = DriverRideHistorySerializer(rides, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def driver_ride_details(request, ride_id):
    try:
        driver = Driver.objects.get(user=request.user)
        ride = Ride.objects.get(id=ride_id, driver=driver)
    except (Driver.DoesNotExist, Ride.DoesNotExist):
        return Response({"error": "Ride not found"}, status=404)

    serializer = DriverRideHistorySerializer(ride)
    return Response(serializer.data)

