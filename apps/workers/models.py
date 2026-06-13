from django.conf import settings
from django.db import models


class Worker(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["user__last_name", "user__first_name", "user__username"]
        verbose_name = "worker"
        verbose_name_plural = "workers"

    def __str__(self) -> str:
        full_name = self.user.get_full_name()
        return full_name or self.user.get_username()
