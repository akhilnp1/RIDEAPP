from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

def push_event(ride_id, event_type, data):
    channel_layer = get_channel_layer()

    async_to_sync(channel_layer.group_send)(
        f"ride_{ride_id}",
        {
            "type": "send_event",   # MUST match consumer method
            "data": {
                "event": event_type,
                **data
            }
        }
    )
