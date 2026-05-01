import random
from django.utils import timezone
from datetime import timedelta
from .models import OTP
from messaging.tasks import send_sms_task

def generate_and_send_otp(phone_number):
    """
    Generates a 6-digit OTP, stores it with 10-min expiry,
    and queues it for SMS delivery. Throttles resends to 1 minute.
    """
    last_otp = OTP.objects.filter(phone_number=phone_number).order_by('-created_at').first()
    if last_otp and timezone.now() < last_otp.created_at + timedelta(minutes=1):
        raise ValueError("Tafadhali subiri dakika 1 kabla ya kuomba nenosiri lingine. (Please wait 1 minute before requesting a new OTP.)")

    # Remove older OTPs for this number when a new one is requested
    OTP.objects.filter(phone_number=phone_number).delete()

    code = str(random.randint(100000, 999999))
    expires_at = timezone.now() + timedelta(minutes=10)
    
    OTP.objects.create(
        phone_number=phone_number,
        code=code,
        expires_at=expires_at
    )
    
    # Needs to be bilingual if farmer profile is known, defaulting to Swahili
    message = f"Nenosiri lako la BwanaShamba (OTP) ni: {code}. Litaisha muda baada ya dakika 10."
    send_sms_task.delay([phone_number], message)
    return True

def verify_otp(phone_number, code):
    """
    Verifies if an OTP is valid, unused, and not expired.
    Increments attempts, and locks completely after 3 incorrect tries.
    Returns: (bool success, str message)
    """
    otp = OTP.objects.filter(
        phone_number=phone_number,
        is_used=False,
    ).order_by('-created_at').first()
    
    if not otp:
        return False, "Hakuna nenosiri lililotumwa au limekwisha tumika. (No active OTP found.)"
        
    if timezone.now() > otp.expires_at:
        return False, "Nenosiri limeisha muda. Tafadhali omba lingine. (OTP expired. Please request a new one.)"
        
    if otp.attempts >= 3:
        return False, "Akaunti imefungiwa kwa muda kutokana na majaribio mengi. (Locked out due to too many attempts.)"
        
    if otp.code != code:
        otp.attempts += 1
        otp.save()
        remaining = 3 - otp.attempts
        if remaining == 0:
            return False, "Akaunti imefungiwa kwa muda kutokana na majaribio mengi. (Locked out due to too many attempts.)"
        return False, f"Nenosiri si sahihi. Una majaribio {remaining} yaliyobaki. (Invalid OTP. {remaining} attempts left.)"
        
    otp.is_used = True
    otp.save()
    return True, "Success"
