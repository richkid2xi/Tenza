
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings

from django.utils import timezone

from .crypto import Crypto

crypto = Crypto()

def send_signup_request_email(user_email, signup_link:str, password, staff_id):

    subject = 'Your New Account Credentials - Phoenix Health - USSD'
    from_email = settings.DEFAULT_FROM_EMAIL
    
    # 1. Define variables for the template
    context = {
        'password': password,
        'signup_link': signup_link,
        'staff_id': staff_id
    }

    # 2. Render HTML version
    html_content = render_to_string('signup_request_email.html', context)
    
    # 3. Create Plain Text version (fallback)
    text_content = strip_tags(html_content)

    # 4. Create and send email
    msg = EmailMultiAlternatives(subject, text_content, from_email, [user_email])
    msg.attach_alternative(html_content, "text/html")
    
    try:
        msg.send()
        return True
    except Exception as e:
        # In prod, log this error
        print(f"Email failed: {e}")
        return False

def send_password_change_alert(user_email:str, user_username:str, recovery_link, ip_address):

    subject = "SECURITY ALERT: Veylo Password Changed"
    
    context = {
        'username': user_username,
        'timestamp': timezone.now(),
        'recovery_link': recovery_link,
        'ip_address': ip_address,
    }

    html_body = render_to_string('password_change.html', context)
    
    msg = EmailMultiAlternatives(
        subject=subject,
        body=f"Your password was changed on {context['timestamp']}, by {context['ip_address']}. If this wasn't you, go to: {recovery_link}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user_email] 
    )
    msg.attach_alternative(html_body, "text/html")
    msg.send()