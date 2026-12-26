from django.conf import settings
from django.db import models


class Medicine(models.Model):
    name = models.CharField(max_length=120)
    category = models.CharField(
        max_length=60, blank=True, help_text="e.g. Prenatal, Pain relief, Baby care."
    )
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, help_text="In BDT (৳).")
    image = models.ImageField(upload_to="medicines/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "medicines"

    def __str__(self):
        return self.name


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        DONE = "done", "Done"
        CANCELLED = "cancelled", "Cancelled"

    class Specialization(models.TextChoices):
        GYNECOLOGIST = "Gynecologist", "Gynecologist"
        PEDIATRICIAN = "Pediatrician", "Pediatrician"
        NUTRITIONIST = "Nutritionist", "Nutritionist"
        PSYCHOLOGIST = "Psychologist", "Psychologist"
        GENERAL = "General Physician", "General Physician"

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointments"
    )
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="doctor_appointments",
        limit_choices_to={"role": "doctor"},
    )
    specialization = models.CharField(max_length=40, choices=Specialization.choices)
    date = models.DateField()
    time = models.TimeField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-time"]

    def __str__(self):
        return f"{self.specialization} on {self.date} at {self.time:%H:%M}"


class HealthEntry(models.Model):
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="health_entries"
    )
    date = models.DateField()
    weight_kg = models.DecimalField("weight (kg)", max_digits=5, decimal_places=1, null=True, blank=True)
    blood_pressure = models.CharField("blood pressure", max_length=10, blank=True, help_text="e.g. 120/80")
    glucose_mg_dl = models.DecimalField("glucose (mg/dL)", max_digits=5, decimal_places=1, null=True, blank=True)
    symptoms = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        verbose_name_plural = "health entries"

    def __str__(self):
        return f"{self.patient} · {self.date}"


class MoodCheckIn(models.Model):
    class Mood(models.IntegerChoices):
        VERY_LOW = 1, "Very low"
        LOW = 2, "Low"
        OKAY = 3, "Okay"
        GOOD = 4, "Good"
        GREAT = 5, "Great"

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mood_checkins"
    )
    mood = models.PositiveSmallIntegerField(choices=Mood.choices)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "mood check-ins"

    def __str__(self):
        return f"{self.patient} · {self.get_mood_display()}"


class SOSAlert(models.Model):
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sos_alerts"
    )
    location = models.CharField(max_length=255)
    message = models.TextField(blank=True)
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"SOS from {self.patient} at {self.created_at:%Y-%m-%d %H:%M}"


class AmbulanceBooking(models.Model):
    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        DISPATCHED = "dispatched", "Dispatched"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ambulance_bookings"
    )
    pickup_address = models.CharField(max_length=255)
    contact_phone = models.CharField(max_length=20)
    needed_at = models.DateTimeField("needed at")
    notes = models.TextField(blank=True, help_text="Condition, patient count, anything the crew should know.")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.REQUESTED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Ambulance from {self.pickup_address}"


class NurseBooking(models.Model):
    class Service(models.TextChoices):
        FEW_HOURS = "few_hours", "A few hours"
        POSTPARTUM = "postpartum", "Postpartum care"
        LIVE_IN = "live_in", "Live-in nursing"

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="nurse_bookings"
    )
    service = models.CharField(max_length=20, choices=Service.choices)
    start_date = models.DateField()
    hours_per_day = models.PositiveSmallIntegerField(default=4)
    address = models.CharField(max_length=255)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=12, default="requested")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_service_display()} from {self.start_date}"
