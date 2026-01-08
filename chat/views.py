from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Message
from .serializers import MessageSerializer
from rides.models import Ride

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_message(request):
    ride_id = request.data.get("ride_id")
    text = request.data.get("message")

    if not ride_id or not text:
        return Response({"error": "ride_id and message required"}, status=400)

    try:
        ride = Ride.objects.get(id=ride_id)
    except Ride.DoesNotExist:
        return Response({"error": "Ride not found"}, status=404)

    # Ownership check
    if request.user != ride.user and (not ride.driver or request.user != ride.driver.user):
        return Response({"error": "Not authorized"}, status=403)

    msg = Message.objects.create(
        ride=ride,
        sender=request.user,
        message=text
    )

    return Response(MessageSerializer(msg).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_messages(request, ride_id):
    try:
        ride = Ride.objects.get(id=ride_id)
    except Ride.DoesNotExist:
        return Response({"error": "Ride not found"}, status=404)

    if request.user != ride.user and (not ride.driver or request.user != ride.driver.user):
        return Response({"error": "Not authorized"}, status=403)

    messages = Message.objects.filter(ride=ride).order_by('created_at')
    serializer = MessageSerializer(messages, many=True)

    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_call(request):
    ride_id = request.data.get("ride_id")

    try:
        ride = Ride.objects.get(id=ride_id)
    except Ride.DoesNotExist:
        return Response({"error": "Ride not found"}, status=404)

    if request.user != ride.user and (not ride.driver or request.user != ride.driver.user):
        return Response({"error": "Not authorized"}, status=403)

    return Response({
        "message": "Call initiated",
        "ride_id": ride.id
    })
