from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .otp_service import generate_otp, verify_otp
from .serializers import *




@api_view(['POST'])
def user_signup(request):
    serializer = UserSignupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    phone = serializer.validated_data['phone']
    user, _ = User.objects.get_or_create(phone=phone)

    otp = generate_otp(phone)
    print("OTP:", otp)  # for testing only

    return Response({"message": "OTP sent"})



@api_view(['POST'])
def user_verify_otp(request):
    serializer = OTPVerifySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    phone = serializer.validated_data['phone']
    otp = serializer.validated_data['otp']

    if not verify_otp(phone, otp):
        return Response({"error": "Invalid OTP"}, status=400)

    user = User.objects.get(phone=phone)
    user.is_verified = True
    user.save()

    refresh = RefreshToken.for_user(user)

    return Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh)
    })


# @api_view(['POST'])
# def user_resend_otp(request):
#     phone = request.data.get('phone')
#     generate_otp(phone)
#     return Response({"message": "OTP resent"})

@api_view(['POST'])
def user_resend_otp(request):
    phone = request.data.get('phone')

    if not phone:
        return Response({"error": "phone is required"}, status=400)

    generate_otp(phone)
    return Response({"message": "OTP resent"})



@api_view(['POST'])
def user_login(request):
    phone = request.data.get('phone')

    try:
        user = User.objects.get(phone=phone, is_verified=True)
    except User.DoesNotExist:
        return Response({"error": "User not verified"}, status=400)

    refresh = RefreshToken.for_user(user)
    return Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh)
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    serializer = UserProfileSerializer(request.user)
    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_photo(request):
    serializer = UserPhotoSerializer(
        request.user,
        data=request.data,
        partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response({"message": "Photo updated"})
