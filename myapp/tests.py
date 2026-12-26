from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from users.models import User

from .models import Appointment, HealthEntry, Medicine


def make_user(email, role, **extra):
    return get_user_model().objects.create_user(
        email=email, password="StrongPass!234", role=role, username=email.split("@")[0], **extra
    )


class PublicPagesTests(TestCase):
    def test_public_pages_load(self):
        for name in ["landing", "about", "help", "medicine_list", "login", "signup"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_medicine_search_filters_results(self):
        Medicine.objects.create(name="Paracetamol 500mg", price=Decimal("20"))
        Medicine.objects.create(name="Bandage Roll", price=Decimal("60"))
        response = self.client.get(reverse("medicine_list"), {"q": "bandage"})
        self.assertContains(response, "Bandage Roll")
        self.assertNotContains(response, "Paracetamol")


class AuthTests(TestCase):
    def test_signup_creates_patient_and_logs_in(self):
        response = self.client.post(reverse("signup"), {
            "username": "Tanjina",
            "email": "Tanjina@Example.com",
            "role": "patient",
            "specialization": "",
            "password1": "StrongPass!234",
            "password2": "StrongPass!234",
        })
        self.assertRedirects(response, reverse("dashboard"))
        user = User.objects.get(email="tanjina@example.com")
        self.assertTrue(user.is_patient)

    def test_doctor_signup_requires_specialization(self):
        response = self.client.post(reverse("signup"), {
            "username": "Dr X", "email": "drx@example.com", "role": "doctor",
            "specialization": "", "password1": "StrongPass!234", "password2": "StrongPass!234",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(email="drx@example.com").exists())

    def test_login_with_email(self):
        make_user("nisa@example.com", User.Role.PATIENT)
        response = self.client.post(reverse("login"), {"email": "nisa@example.com", "password": "StrongPass!234"})
        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)

    def test_protected_pages_redirect_anonymous_users(self):
        response = self.client.get(reverse("appointments"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])


class RoleAccessTests(TestCase):
    def setUp(self):
        self.patient = make_user("p@example.com", User.Role.PATIENT)
        self.doctor = make_user("d@example.com", User.Role.DOCTOR, specialization="Gynecologist")
        self.admin = make_user("a@example.com", User.Role.ADMIN)

    def test_patient_cannot_open_doctor_queue(self):
        self.client.force_login(self.patient)
        response = self.client.get(reverse("doctor_appointments"))
        self.assertRedirects(response, reverse("dashboard"))

    def test_doctor_cannot_book_as_patient(self):
        self.client.force_login(self.doctor)
        self.assertRedirects(self.client.get(reverse("health")), reverse("dashboard"))

    def test_only_admin_can_add_medicine(self):
        self.client.force_login(self.patient)
        self.assertRedirects(self.client.get(reverse("medicine_create")), reverse("dashboard"))
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("medicine_create")).status_code, 200)


class AppointmentFlowTests(TestCase):
    def setUp(self):
        self.patient = make_user("p@example.com", User.Role.PATIENT)
        self.doctor = make_user("d@example.com", User.Role.DOCTOR, specialization="Gynecologist")
        self.other_doctor = make_user("d2@example.com", User.Role.DOCTOR, specialization="Pediatrician")
        self.client.force_login(self.patient)

    def test_patient_books_and_doctor_sees_only_own_requests(self):
        future = timezone.localdate() + timedelta(days=3)
        self.client.post(reverse("appointments"), {
            "doctor": self.doctor.pk, "specialization": "Gynecologist",
            "date": future.isoformat(), "time": "11:00", "reason": "Checkup",
        })
        appt = Appointment.objects.get()
        self.assertEqual(appt.patient, self.patient)

        self.client.force_login(self.other_doctor)
        self.assertNotContains(self.client.get(reverse("doctor_appointments")), "Checkup")

        self.client.force_login(self.doctor)
        response = self.client.post(
            reverse("update_appointment_status", args=[appt.pk]), {"status": "confirmed"}
        )
        self.assertRedirects(response, reverse("doctor_appointments"))
        appt.refresh_from_db()
        self.assertEqual(appt.status, "confirmed")

    def test_patient_cannot_book_in_the_past(self):
        past = timezone.localdate() - timedelta(days=1)
        self.client.post(reverse("appointments"), {
            "doctor": self.doctor.pk, "specialization": "Gynecologist",
            "date": past.isoformat(), "time": "11:00", "reason": "Old",
        })
        self.assertFalse(Appointment.objects.exists())

    def test_patient_can_cancel_own_appointment_only(self):
        appt = Appointment.objects.create(
            patient=self.patient, doctor=self.doctor, specialization="Gynecologist",
            date=timezone.localdate() + timedelta(days=2), time="10:00",
        )
        self.client.post(reverse("cancel_appointment", args=[appt.pk]))
        appt.refresh_from_db()
        self.assertEqual(appt.status, "cancelled")


class HealthTests(TestCase):
    def setUp(self):
        self.patient = make_user("p@example.com", User.Role.PATIENT)
        self.other = make_user("o@example.com", User.Role.PATIENT)
        self.client.force_login(self.patient)

    def test_health_entry_saved_for_current_user(self):
        self.client.post(reverse("health"), {
            "date": timezone.localdate().isoformat(), "weight_kg": "64.5",
            "blood_pressure": "120/80", "glucose_mg_dl": "", "symptoms": "",
        })
        entry = HealthEntry.objects.get()
        self.assertEqual(entry.patient, self.patient)

    def test_empty_health_entry_rejected(self):
        self.client.post(reverse("health"), {
            "date": timezone.localdate().isoformat(), "weight_kg": "",
            "blood_pressure": "", "glucose_mg_dl": "", "symptoms": "",
        })
        self.assertFalse(HealthEntry.objects.exists())

    def test_cannot_delete_someone_elses_entry(self):
        entry = HealthEntry.objects.create(patient=self.other, date=timezone.localdate(), weight_kg=Decimal("60"))
        self.client.post(reverse("delete_health_entry", args=[entry.pk]))
        self.assertTrue(HealthEntry.objects.filter(pk=entry.pk).exists())


class EmergencyTests(TestCase):
    def test_sos_creates_alert_for_patient(self):
        patient = make_user("p@example.com", User.Role.PATIENT)
        self.client.force_login(patient)
        self.client.post(reverse("emergency"), {"location": "Uttara, Dhaka", "message": "Bleeding"})
        self.assertEqual(patient.sos_alerts.count(), 1)
