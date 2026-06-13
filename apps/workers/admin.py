from django.contrib import admin

from apps.workers.models import Worker


@admin.register(Worker)
class WorkerAdmin(admin.ModelAdmin):
    list_display = ["user", "phone_number", "is_active"]
    list_filter = ["is_active", "created_at"]
    search_fields = [
        "user__username",
        "user__first_name",
        "user__last_name",
        "phone_number",
    ]
