from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import EmergencyContact, SOSAlert
from .serializers import EmergencyContactSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def sos(request):
    lat = request.data.get("latitude")
    lng = request.data.get("longitude")

    SOSAlert.objects.create(
        user=request.user,
        latitude=lat,
        longitude=lng
    )

    return Response({
        "message": "SOS alert triggered"
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def share_live_location(request):
    lat = request.data.get("latitude")
    lng = request.data.get("longitude")

    if not lat or not lng:
        return Response({"error": "latitude and longitude required"}, status=400)

    return Response({
        "message": "Live location shared",
        "latitude": lat,
        "longitude": lng
    })



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def emergency_contacts(request):
    contacts = EmergencyContact.objects.filter(user=request.user)
    serializer = EmergencyContactSerializer(contacts, many=True)
    return Response(serializer.data)



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_contact(request):
    name = request.data.get("name")
    phone = request.data.get("phone")

    if not name or not phone:
        return Response({"error": "name and phone required"}, status=400)

    contact = EmergencyContact.objects.create(
        user=request.user,
        name=name,
        phone=phone
    )

    return Response(EmergencyContactSerializer(contact).data)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def remove_contact(request):
    contact_id = request.data.get("contact_id")

    try:
        contact = EmergencyContact.objects.get(
            id=contact_id,
            user=request.user
        )
    except EmergencyContact.DoesNotExist:
        return Response({"error": "Contact not found"}, status=404)

    contact.delete()
    return Response({"message": "Contact removed"})
