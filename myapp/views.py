from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from users.decorators import role_required
from users.models import User

from .forms import (
    AmbulanceForm,
    AppointmentForm,
    HealthEntryForm,
    MedicineForm,
    MoodCheckInForm,
    NurseForm,
    SOSForm,
)
from .models import (
    AmbulanceBooking,
    Appointment,
    HealthEntry,
    Medicine,
    MoodCheckIn,
    NurseBooking,
    SOSAlert,
)

PATIENT = User.Role.PATIENT
DOCTOR = User.Role.DOCTOR
ADMIN = User.Role.ADMIN


# ---------- public pages ----------

def landing(request):
    return render(request, "landing.html")


def about(request):
    return render(request, "about.html")


def help_page(request):
    return render(request, "help.html")


# ---------- dashboard ----------

@login_required
def dashboard(request):
    user = request.user
    context = {
        "upcoming": [],
        "recent_health": [],
    }
    if user.is_patient:
        context["upcoming"] = user.appointments.exclude(status__in=["cancelled", "done"])[:3]
        context["recent_health"] = user.health_entries.all()[:3]
    return render(request, "dashboard.html", context)


# ---------- appointments ----------

@role_required(PATIENT)
def appointments(request):
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appt = form.save(commit=False)
            appt.patient = request.user
            appt.save()
            messages.success(request, "Appointment requested. The doctor will confirm it.")
            return redirect("appointments")
    else:
        form = AppointmentForm()
    mine = request.user.appointments.select_related("doctor")
    return render(request, "appointments.html", {"form": form, "appointments": mine})


@role_required(PATIENT)
@require_POST
def cancel_appointment(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, patient=request.user)
    if appt.status in ("pending", "confirmed"):
        appt.status = Appointment.Status.CANCELLED
        appt.save(update_fields=["status"])
        messages.info(request, "Appointment cancelled.")
    return redirect("appointments")


@role_required(DOCTOR)
def doctor_appointments(request):
    queue = Appointment.objects.filter(doctor=request.user).select_related("patient")
    return render(request, "doctor_appointments.html", {
        "appointments": queue,
        "statuses": Appointment.Status.choices,
    })


@role_required(DOCTOR)
@require_POST
def update_appointment_status(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, doctor=request.user)
    new_status = request.POST.get("status")
    valid = dict(Appointment.Status.choices)
    if new_status in valid:
        appt.status = new_status
        appt.save(update_fields=["status"])
        messages.success(request, f"Marked as {valid[new_status].lower()}.")
    return redirect("doctor_appointments")


# ---------- health tracking ----------

@role_required(PATIENT)
def health(request):
    if request.method == "POST":
        form = HealthEntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.patient = request.user
            entry.save()
            messages.success(request, "Entry saved.")
            return redirect("health")
    else:
        form = HealthEntryForm(initial={"date": timezone.localdate()})
    entries = request.user.health_entries.all()
    return render(request, "health.html", {"form": form, "entries": entries})


@role_required(PATIENT)
@require_POST
def delete_health_entry(request, pk):
    entry = get_object_or_404(HealthEntry, pk=pk, patient=request.user)
    entry.delete()
    messages.info(request, "Entry deleted.")
    return redirect("health")


# ---------- mental wellness ----------

@role_required(PATIENT)
def mental(request):
    if request.method == "POST":
        form = MoodCheckInForm(request.POST)
        if form.is_valid():
            checkin = form.save(commit=False)
            checkin.patient = request.user
            checkin.save()
            messages.success(request, "Thanks for checking in. Be gentle with yourself.")
            return redirect("mental")
    else:
        form = MoodCheckInForm()
    history = request.user.mood_checkins.all()[:10]
    return render(request, "mental.html", {"form": form, "history": history})


# ---------- emergency, ambulance, nurse ----------

@role_required(PATIENT)
def emergency(request):
    if request.method == "POST":
        form = SOSForm(request.POST)
        if form.is_valid():
            alert = form.save(commit=False)
            alert.patient = request.user
            alert.save()
            messages.success(request, "SOS sent. Stay where you are if it is safe, and keep your phone on.")
            return redirect("emergency")
    else:
        form = SOSForm()
    alerts = request.user.sos_alerts.all()[:5]
    return render(request, "emergency.html", {"form": form, "alerts": alerts})


@role_required(PATIENT)
def ambulance(request):
    if request.method == "POST":
        form = AmbulanceForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.patient = request.user
            booking.save()
            messages.success(request, "Ambulance requested. We will call you to confirm.")
            return redirect("ambulance")
    else:
        form = AmbulanceForm()
    bookings = request.user.ambulance_bookings.all()[:5]
    return render(request, "ambulance.html", {"form": form, "bookings": bookings})


@role_required(PATIENT)
def nurse(request):
    if request.method == "POST":
        form = NurseForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.patient = request.user
            booking.save()
            messages.success(request, "Nurse request received. We will be in touch soon.")
            return redirect("nurse")
    else:
        form = NurseForm()
    bookings = request.user.nurse_bookings.all()[:5]
    return render(request, "nurse.html", {"form": form, "bookings": bookings})


# ---------- medicine corner ----------

def medicine_list(request):
    q = request.GET.get("q", "").strip()
    medicines = Medicine.objects.all()
    if q:
        medicines = medicines.filter(Q(name__icontains=q) | Q(category__icontains=q))
    return render(request, "medicine_list.html", {"medicines": medicines, "q": q})


def medicine_detail(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    return render(request, "medicine_detail.html", {"medicine": medicine})


@role_required(ADMIN)
def medicine_create(request):
    form = MedicineForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        medicine = form.save()
        messages.success(request, f"{medicine.name} added.")
        return redirect("medicine_detail", pk=medicine.pk)
    return render(request, "medicine_form.html", {"form": form, "editing": False})


@role_required(ADMIN)
def medicine_update(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    form = MedicineForm(request.POST or None, request.FILES or None, instance=medicine)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{medicine.name} updated.")
        return redirect("medicine_detail", pk=medicine.pk)
    return render(request, "medicine_form.html", {"form": form, "editing": True, "medicine": medicine})


@role_required(ADMIN)
@require_POST
def medicine_delete(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk)
    name = medicine.name
    medicine.delete()
    messages.info(request, f"{name} removed.")
    return redirect("medicine_list")
