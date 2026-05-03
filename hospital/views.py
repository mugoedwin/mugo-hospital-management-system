from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.utils import OperationalError, ProgrammingError
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import AppointmentForm, ContactForm
from .models import Appointment, Booking, Doctor


def _display_name(raw_name):
    cleaned = (raw_name or "").replace("Name:", "").strip()
    return cleaned.lstrip(":").strip()


def home_view(request):
    doctors = Doctor.objects.all()
    for doctor in doctors:
        doctor.display_name = _display_name(doctor.name)
    return render(request, "home.html", {"doctors": doctors})


def about_view(request):
    return render(request, "about.html")


def services_view(request):
    return render(request, "services.html")


def doctors(request):
    doctors_list = Doctor.objects.all()
    for doctor in doctors_list:
        doctor.display_name = _display_name(doctor.name)
    return render(request, "doctors.html", {"doctors": doctors_list})


def doctor_list(request):
    doctors = Doctor.objects.all()
    for doctor in doctors:
        doctor.display_name = _display_name(doctor.name)
    return render(request, "doctor_list.html", {"doctors": doctors})


def add_doctor(request):
    from .forms import DoctorForm

    form = DoctorForm()

    if request.method == "POST":
        form = DoctorForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("doctor_list")

    return render(request, "add_doctor.html", {"form": form})


def edit_doctor(request, id):
    from .forms import DoctorForm

    doctor = Doctor.objects.get(id=id)
    form = DoctorForm(instance=doctor)

    if request.method == "POST":
        form = DoctorForm(request.POST, request.FILES, instance=doctor)
        if form.is_valid():
            form.save()
            return redirect("doctor_list")

    return render(request, "edit_doctor.html", {"form": form, "doctor": doctor})



def delete_doctor(request, id):
    doctor = Doctor.objects.get(id=id)
    doctor.delete()
    return redirect('doctor_list')

def contact_view(request):
    if request.method == "POST":
        contact_form = ContactForm(request.POST)
        if contact_form.is_valid():
            messages.success(request, "Your message has been received. Our team will contact you shortly.")
            return redirect("contact")
        messages.error(request, "Please fix contact form errors and submit again.")
        return render(request, "contact.html", {"contact_form": contact_form})

    contact_form = ContactForm()
    return render(request, "contact.html", {"contact_form": contact_form})


def is_admin(user):
    return user.is_staff or user.is_superuser


@login_required(login_url="/admin/login/")
@user_passes_test(is_admin, login_url="/admin/login/")
def dashboard(request):
    today = timezone.localdate()
    average_fee_kes = 7500

    appointment_table_available = True
    try:
        total_appointments_legacy = Appointment.objects.count()
    except (OperationalError, ProgrammingError):
        appointment_table_available = False
        total_appointments_legacy = 0

    total_bookings = Booking.objects.count()
    total_appointments = total_bookings + total_appointments_legacy

    booking_emails = {
        email.strip().lower()
        for email in Booking.objects.exclude(email__isnull=True).exclude(email__exact="").values_list("email", flat=True)
    }
    appointment_contacts = set()
    if appointment_table_available:
        appointment_contacts = {
            phone.strip().lower()
            for phone in Appointment.objects.exclude(phone__isnull=True).exclude(phone__exact="").values_list("phone", flat=True)
        }
    total_patients = len(booking_emails | appointment_contacts)

    appointments_today = Booking.objects.filter(appointment_date=today).count()
    if appointment_table_available:
        appointments_today += Appointment.objects.filter(date=today).count()
    patients_registered = total_bookings

    doctors_on_duty = 0
    if appointment_table_available:
        doctors_on_duty = (
            Appointment.objects.filter(date=today)
            .exclude(doctor__isnull=True)
            .values("doctor")
            .distinct()
            .count()
        )
    doctors_available = doctors_on_duty if doctors_on_duty > 0 else 18

    emergency_cases = Booking.objects.filter(appointment_date=today, department__iexact="emergency").count()
    if appointment_table_available:
        emergency_cases += (
            Appointment.objects.filter(date=today, doctor__specialization__icontains="emergency")
            .count()
        )

    month_bookings = Booking.objects.filter(
        appointment_date__year=today.year,
        appointment_date__month=today.month,
    ).count()
    month_legacy = 0
    if appointment_table_available:
        month_legacy = Appointment.objects.filter(
            date__year=today.year,
            date__month=today.month,
        ).count()
    estimated_revenue = (month_bookings + month_legacy) * average_fee_kes

    recent_booking_rows = [
        {
            "name": booking.name,
            "email": booking.email,
            "care_unit": booking.department,
            "appointment_date": booking.appointment_date,
            "submitted_at": booking.submitted_at,
            "source": "Appointment Booking",
        }
        for booking in Booking.objects.order_by("-submitted_at")[:12]
    ]
    recent_legacy_rows = []
    if appointment_table_available:
        recent_legacy_rows = [
            {
                "name": appointment.patient_name,
                "email": appointment.phone,
                "care_unit": appointment.doctor.name if appointment.doctor_id else "General",
                "appointment_date": appointment.date,
                "submitted_at": appointment.created_at,
                "source": "Legacy Form",
            }
            for appointment in Appointment.objects.order_by("-created_at")[:12]
        ]
    recent_patients = sorted(
        [*recent_booking_rows, *recent_legacy_rows],
        key=lambda row: row["submitted_at"],
        reverse=True,
    )[:12]

    context = {
        "appointments_today": appointments_today,
        "doctors_available": doctors_available,
        "doctors_on_duty": doctors_on_duty,
        "emergency_cases": emergency_cases,
        "estimated_revenue_display": f"{estimated_revenue:,}",
        "patients_registered": patients_registered,
        "recent_patients": recent_patients,
        "total_appointments": total_appointments,
        "total_patients": total_patients,
        "today": today,
    }
    return render(request, "dashboard.html", context)


def book_appointment(request):
    form = AppointmentForm()

    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Appointment booked successfully! You will receive a confirmation shortly.")
            return redirect("book_appointment")
        messages.error(request, "Please fill all required fields correctly and try again.")

    return render(request, "book_appointment.html", {"form": form})


def success(request):
    return render(request, "success.html")

