from channels.generic.websocket import WebsocketConsumer
import json
from location.geo import update_driver_location


class DriverLocationConsumer(WebsocketConsumer):
    def receive(self, text_data):
        data = json.loads(text_data)
        update_driver_location(
            data['driver_id'],
            data['lat'],
            data['lng']
        )
