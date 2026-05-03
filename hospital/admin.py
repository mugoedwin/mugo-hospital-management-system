from django.contrib import admin

from .models import Appointment, Booking, Doctor, Payment


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "department", "appointment_date", "submitted_at")
    list_filter = ("department", "appointment_date", "submitted_at")
    search_fields = ("name", "email", "department")
    ordering = ("-submitted_at",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("patient_name", "phone", "doctor", "date", "time", "status", "created_at")
    list_filter = ("status", "date", "doctor")
    search_fields = ("patient_name", "phone", "doctor__name")
    ordering = ("-created_at",)
    list_editable = ("status",)
    actions = ("mark_approved", "mark_cancelled", "mark_rescheduled")

    @admin.action(description="Approve selected appointments")
    def mark_approved(self, request, queryset):
        queryset.update(status="Approved")

    @admin.action(description="Cancel selected appointments")
    def mark_cancelled(self, request, queryset):
        queryset.update(status="Cancelled")

    @admin.action(description="Reschedule selected appointments")
    def mark_rescheduled(self, request, queryset):
        queryset.update(status="Rescheduled")


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("name", "specialization", "experience")
    list_filter = ("specialization",)
    search_fields = ("name", "specialization", "bio")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("patient_name", "phone_number", "amount", "transaction_id", "status", "date")
    list_filter = ("status", "date")
    search_fields = ("patient_name", "phone_number", "transaction_id")
    ordering = ("-date",)
