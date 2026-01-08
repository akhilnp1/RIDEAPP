from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import AppConfig, Banner
from .serializers import AppConfigSerializer, BannerSerializer


@api_view(['GET'])
def app_version(request):
    config = AppConfig.objects.order_by("-id").first()
    if not config:
        return Response({"app_version": "1.0.0", "force_update": False})

    serializer = AppConfigSerializer(config)
    return Response(serializer.data)

@api_view(['GET'])
def banners(request):
    banners = Banner.objects.filter(is_active=True)
    serializer = BannerSerializer(banners, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def currencies(request):
    return Response([
        {"code": "INR", "symbol": "₹"},
        {"code": "USD", "symbol": "$"}
    ])

@api_view(['GET'])
def languages(request):
    return Response([
        {"code": "en", "name": "English"},
        {"code": "hi", "name": "Hindi"},
        {"code": "ml", "name": "Malayalam"}
    ])


@api_view(['GET'])
def ride_types(request):
    return Response([
        {"type": "AUTO", "label": "Auto"},
        {"type": "BIKE", "label": "Bike"},
        {"type": "CAR", "label": "Car"}
    ])
