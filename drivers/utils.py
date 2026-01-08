from decimal import Decimal
from .models import DriverWallet, DriverWalletTransaction

def credit_driver(driver, amount):
    commission = Decimal('0.20')
    driver_share = amount * (Decimal('1.00') - commission)

    wallet, _ = DriverWallet.objects.get_or_create(driver=driver)
    wallet.balance += driver_share
    wallet.save()

    DriverWalletTransaction.objects.create(
        wallet=wallet,
        amount=driver_share,
        transaction_type='CREDIT',
        description='Ride earning'
    )
