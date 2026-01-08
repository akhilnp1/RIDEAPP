from django.urls import path
from accounts.admin_views import (
    admin_users,
    admin_drivers,
    approve_driver,
    block_driver,
    block_user,
)

urlpatterns = [
    path('users', admin_users),
    path('drivers', admin_drivers),
    path('driver/approval', approve_driver),
    path('driver/block', block_driver),
    path('user/block', block_user),
]

from .admin_views import (
    admin_rides,
    admin_ride_details,
    admin_cancel_ride,
)

urlpatterns += [
    path('rides', admin_rides),
    path('rides/<int:ride_id>', admin_ride_details),
    path('rides/cancel', admin_cancel_ride),
]

from .admin_views import (
    admin_transactions,
    admin_driver_payout_requests,
    approve_driver_payout,
)

urlpatterns += [
    path('transactions', admin_transactions),
    path('driver-payout-requests', admin_driver_payout_requests),
    path('driver/payout-approve', approve_driver_payout),
]

from .admin_views import update_fare, create_promo, list_promos

urlpatterns += [
    path('fare/update', update_fare),
    path('promo/create', create_promo),
    path('promo/list', list_promos),
]

