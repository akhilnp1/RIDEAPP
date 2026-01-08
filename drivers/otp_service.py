import redis
import random

r = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)

def generate_driver_otp(phone):
    otp = str(random.randint(100000, 999999))
    r.setex(f"driver_otp:{phone}", 300, otp)
    print("DRIVER OTP:", otp)   # 👈 ADD THIS
    return otp


def verify_driver_otp(phone, otp):
    saved = r.get(f"driver_otp:{phone}")
    return saved == otp
