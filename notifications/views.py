from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Device, Notification
from .serializers import NotificationSerializer

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def register_device(request):
    device_token = request.data.get("device_token")
    platform = request.data.get("platform")

    if not device_token or not platform:
        return Response({"error": "device_token and platform required"}, status=400)

    Device.objects.update_or_create(
        user=request.user,
        device_token=device_token,
        defaults={"platform": platform}
    )

    return Response({"message": "Device registered successfully"})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def notification_list(request):
    notifications = Notification.objects.filter(
        user=request.user
    ).order_by('-created_at')

    serializer = NotificationSerializer(notifications, many=True)
    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def mark_read(request):
    notification_id = request.data.get("notification_id")

    try:
        notification = Notification.objects.get(
            id=notification_id,
            user=request.user
        )
    except Notification.DoesNotExist:
        return Response({"error": "Notification not found"}, status=404)

    notification.is_read = True
    notification.save()

    return Response({"message": "Notification marked as read"})
