from django.contrib import admin

from apps.clients.models import Client


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ["last_name", "first_name", "phone_number", "is_active"]
    list_filter = ["is_active", "created_at"]
    search_fields = ["first_name", "last_name", "phone_number", "address", "notes"]
    ordering = ["last_name", "first_name"]
