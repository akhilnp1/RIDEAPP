import redis

r = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)

DRIVER_GEO_KEY = "drivers:geo"

def add_driver_location(driver_id, lat, lng):
    r.geoadd(DRIVER_GEO_KEY, (lng, lat, driver_id))

def remove_driver(driver_id):
    r.zrem(DRIVER_GEO_KEY, driver_id)
