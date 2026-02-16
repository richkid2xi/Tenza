

"""from ..models import 
from django.db import transaction


def log_auth_event(user, identifyer:str, is_anonymous:bool, action:str, success:bool, ip_address:str, device:str) -> bool:

    try:
        with transaction.atomic():
            User_Auth_Logs.objects.create(

                user=user,
                identity=identifyer,
                is_anonymous=is_anonymous,
                action=action,
                success=success,
                ip_address=ip_address,
                device=device
            )

        return True
    except Exception as e:
        print(f"Logging Error: {e}")
        return False"""