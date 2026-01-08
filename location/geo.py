from .redis_client import r

def update_driver_location(driver_id, lat, lng):
    r.geoadd("drivers_geo", lng, lat, driver_id)

def get_nearby_drivers(lat, lng, radius_km=5):
    return r.georadius("drivers_geo", lng, lat, radius_km, unit='km')
