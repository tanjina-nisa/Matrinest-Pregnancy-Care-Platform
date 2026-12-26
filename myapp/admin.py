from django.contrib import admin

from .models import (
    AmbulanceBooking,
    Appointment,
    HealthEntry,
    Medicine,
    MoodCheckIn,
    NurseBooking,
    SOSAlert,
)


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price")
    search_fields = ("name", "category")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "specialization", "date", "time", "status")
    list_filter = ("status", "specialization", "date")
    search_fields = ("patient__email", "doctor__email")


@admin.register(HealthEntry)
class HealthEntryAdmin(admin.ModelAdmin):
    list_display = ("patient", "date", "weight_kg", "blood_pressure", "glucose_mg_dl")
    list_filter = ("date",)


@admin.register(MoodCheckIn)
class MoodCheckInAdmin(admin.ModelAdmin):
    list_display = ("patient", "mood", "created_at")
    list_filter = ("mood",)


@admin.register(SOSAlert)
class SOSAlertAdmin(admin.ModelAdmin):
    list_display = ("patient", "location", "resolved", "created_at")
    list_filter = ("resolved",)
    list_editable = ("resolved",)


@admin.register(AmbulanceBooking)
class AmbulanceBookingAdmin(admin.ModelAdmin):
    list_display = ("patient", "pickup_address", "needed_at", "status")
    list_filter = ("status",)
    list_editable = ("status",)


@admin.register(NurseBooking)
class NurseBookingAdmin(admin.ModelAdmin):
    list_display = ("patient", "service", "start_date", "status")
    list_filter = ("service", "status")
