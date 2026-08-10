from django.contrib import admin
from django.utils.html import format_html

from .models import BanquetHall, Booking, Hall


@admin.register(BanquetHall)
class BanquetHallAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "owner")
    search_fields = ("name", "owner__username")


@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display = ("name", "banquet_hall", "capacity", "price_per_hour")
    list_filter = ("banquet_hall",)
    search_fields = ("name", "banquet_hall__name")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "hall",
        "date",
        "time",
        "client_name",
        "client_whatsapp",
        "people_count",
        "status",
    )
    list_editable = ("status",)
    list_filter = ("status", "date", "hall")
    search_fields = ("hall__name", "client_name", "client_phone")

    @admin.display(description="Телефон")
    def client_whatsapp(self, obj):
        phone = obj.client_phone.replace("+", "").replace(" ", "")
        return format_html(
            '<a href="https://wa.me/{}" target="_blank">{}</a>',
            phone,
            obj.client_phone,
        )
