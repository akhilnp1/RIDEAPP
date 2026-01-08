from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Wallet, WalletTransaction
from .serializers import AddMoneySerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def wallet_balance(request):
    wallet, _ = Wallet.objects.get_or_create(user=request.user)

    return Response({
        "balance": wallet.balance
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_money(request):
    serializer = AddMoneySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    amount = serializer.validated_data['amount']

    wallet, _ = Wallet.objects.get_or_create(user=request.user)
    wallet.balance += amount
    wallet.save()

    WalletTransaction.objects.create(
        wallet=wallet,
        amount=amount,
        transaction_type='CREDIT',
        description='Wallet top-up'
    )

    return Response({
        "message": "Money added successfully",
        "new_balance": wallet.balance
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def wallet_history(request):
    wallet, _ = Wallet.objects.get_or_create(user=request.user)

    transactions = WalletTransaction.objects.filter(wallet=wallet).order_by('-created_at')

    data = []
    for tx in transactions:
        data.append({
            "amount": tx.amount,
            "type": tx.transaction_type,
            "description": tx.description,
            "date": tx.created_at
        })

    return Response({"history": data})
