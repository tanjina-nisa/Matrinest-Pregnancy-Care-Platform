from django import forms
from django.utils import timezone

from users.models import User

from .models import (
    AmbulanceBooking,
    Appointment,
    HealthEntry,
    Medicine,
    MoodCheckIn,
    NurseBooking,
    SOSAlert,
)

DATE_WIDGET = forms.DateInput(attrs={"type": "date"})
TIME_WIDGET = forms.TimeInput(attrs={"type": "time"})
DATETIME_WIDGET = forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")


class AppointmentForm(forms.ModelForm):
    doctor = forms.ModelChoiceField(
        queryset=User.objects.none(), label="Doctor", empty_label="Choose a doctor"
    )

    class Meta:
        model = Appointment
        fields = ["doctor", "specialization", "date", "time", "reason"]
        widgets = {"date": DATE_WIDGET, "time": TIME_WIDGET, "reason": forms.Textarea(attrs={"rows": 3})}
        labels = {"reason": "Reason"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["doctor"].queryset = User.objects.filter(role=User.Role.DOCTOR).order_by("username")
        self.fields["doctor"].label_from_instance = lambda d: (
            f"{d.display_name} ({d.specialization or 'Doctor'})"
        )

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Pick today or a future date.")
        return date


class HealthEntryForm(forms.ModelForm):
    class Meta:
        model = HealthEntry
        fields = ["date", "weight_kg", "blood_pressure", "glucose_mg_dl", "symptoms"]
        widgets = {"date": DATE_WIDGET, "symptoms": forms.Textarea(attrs={"rows": 3})}

    def clean(self):
        data = super().clean()
        if not any([data.get("weight_kg"), data.get("blood_pressure"), data.get("glucose_mg_dl"), data.get("symptoms")]):
            raise forms.ValidationError("Add at least one reading or a symptom.")
        return data


class MoodCheckInForm(forms.ModelForm):
    class Meta:
        model = MoodCheckIn
        fields = ["mood", "note"]
        widgets = {"note": forms.Textarea(attrs={"rows": 3})}
        labels = {"mood": "How are you feeling?", "note": "Anything on your mind? (optional)"}


class SOSForm(forms.ModelForm):
    class Meta:
        model = SOSAlert
        fields = ["location", "message"]
        labels = {"location": "Where are you?", "message": "What is happening? (optional)"}
        widgets = {"message": forms.Textarea(attrs={"rows": 2})}


class AmbulanceForm(forms.ModelForm):
    class Meta:
        model = AmbulanceBooking
        fields = ["pickup_address", "contact_phone", "needed_at", "notes"]
        labels = {"pickup_address": "Pickup address", "contact_phone": "Contact phone", "needed_at": "Needed at"}
        widgets = {"needed_at": DATETIME_WIDGET, "notes": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["needed_at"].input_formats = ["%Y-%m-%dT%H:%M"]


class NurseForm(forms.ModelForm):
    class Meta:
        model = NurseBooking
        fields = ["service", "start_date", "hours_per_day", "address", "notes"]
        labels = {"start_date": "Start date", "hours_per_day": "Hours per day", "address": "Address"}
        widgets = {"start_date": DATE_WIDGET, "notes": forms.Textarea(attrs={"rows": 3})}


class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = ["name", "category", "description", "price", "image"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}
        labels = {"price": "Price (৳)"}
