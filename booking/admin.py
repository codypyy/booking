from django.contrib import admin

from booking.models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "customer",
        "service",
        "start_at",
        "end_at",
        "total_price",
        "status"
    ]

    list_filter = ["status"]

    readonly_fields = [
        "customer",
        "service",
        "slot",
        "start_at",
        "end_at",
        "total_price",
        "status",
        "created_at"
    ]
