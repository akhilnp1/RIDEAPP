import redis

r = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)

def set_driver_location(ride_id, lat, lng):
    key = f"ride:{ride_id}:driver_location"
    r.hset(key, mapping={
        "lat": lat,
        "lng": lng
    })
    r.expire(key, 600)  # auto-expire after 10 minutes

def get_driver_location(ride_id):
    key = f"ride:{ride_id}:driver_location"
    data = r.hgetall(key)
    return data if data else None
