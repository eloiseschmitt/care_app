from django.conf import settings
from django.core.mail import send_mail


def send_alert_email(subject: str, body: str) -> bool:
    recipient = settings.ALERT_RECIPIENT_EMAIL
    if not recipient:
        return False

    sent_count = send_mail(
        subject=subject,
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=False,
    )
    return sent_count > 0
