from django.contrib import admin

from .models import Booking, Destination, Package


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ("name", "region", "price_from", "rating")


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ("title", "theme")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("name", "destination", "travel_date", "guests", "created")
