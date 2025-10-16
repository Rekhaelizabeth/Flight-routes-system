from django.contrib import admin

from .models import Airport, Route


@admin.register(Airport)
class AirportAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "created_at", "updated_at")
    search_fields = ("code", "name")
    ordering = ("code",)


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ("origin", "destination", "position", "duration", "created_at")
    list_filter = ("position",)
    autocomplete_fields = ("origin", "destination")
    search_fields = ("origin__code", "destination__code")
