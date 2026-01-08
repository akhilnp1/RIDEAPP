from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import PaymentMethod, Payment
from .serializers import AddCardSerializer, PaymentSerializer
from rides.models import Ride

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_methods(request):
    methods = PaymentMethod.objects.filter(user=request.user, is_active=True)

    data = []
    for m in methods:
        data.append({
            "id": m.id,
            "card": f"{m.card_type} ****{m.card_last4}"
        })

    return Response({"methods": data})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_card(request):
    serializer = AddCardSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    card_number = serializer.validated_data['card_number']
    card_type = serializer.validated_data['card_type']

    PaymentMethod.objects.create(
        user=request.user,
        card_last4=card_number[-4:],
        card_type=card_type
    )

    return Response({"message": "Card added successfully"})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def remove_card(request):
    card_id = request.data.get("card_id")

    try:
        card = PaymentMethod.objects.get(id=card_id, user=request.user)
    except PaymentMethod.DoesNotExist:
        return Response({"error": "Card not found"}, status=404)

    card.is_active = False
    card.save()

    return Response({"message": "Card removed"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def pay_for_ride(request):
    serializer = PaymentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    ride_id = serializer.validated_data['ride_id']

    try:
        ride = Ride.objects.get(id=ride_id, user=request.user)
    except Ride.DoesNotExist:
        return Response({"error": "Ride not found"}, status=404)

    if ride.status != 'COMPLETED':
        return Response({"error": "Ride not completed"}, status=400)

    if Payment.objects.filter(ride=ride).exists():
        return Response({"error": "Already paid"}, status=400)

    Payment.objects.create(
        user=request.user,
        ride=ride,
        amount=ride.final_fare,
        status='PAID'
    )

    return Response({"message": "Payment successful"})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def invoice(request, ride_id):
    try:
        payment = Payment.objects.get(ride_id=ride_id, user=request.user)
    except Payment.DoesNotExist:
        return Response({"error": "Invoice not found"}, status=404)

    return Response({
        "ride_id": payment.ride.id,
        "amount": payment.amount,
        "status": payment.status,
        "paid_at": payment.created_at
    })
