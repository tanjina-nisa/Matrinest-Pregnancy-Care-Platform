"""Create demo accounts and medicines so the app can be explored locally.

Usage:  python manage.py seed_demo
Default password for every demo account: DemoPass123!
Never run this against production with real data in place.
"""
from decimal import Decimal

from django.core.management.base import BaseCommand

from myapp.models import Medicine
from users.models import User

DEMO_PASSWORD = "DemoPass123!"

MEDICINES = [
    ("Prenatal Multivitamins", "Prenatal", "Daily essential vitamins for pregnancy.", "850"),
    ("Paracetamol 500mg", "Pain relief", "For fever and mild pain relief.", "20"),
    ("Iron & Folic Acid", "Prenatal", "Supports healthy blood during pregnancy.", "180"),
    ("Baby Diaper Rash Cream", "Baby care", "Gentle relief for sensitive baby skin.", "350"),
    ("Antacid Syrup", "Digestive", "Relief from acidity and indigestion.", "150"),
    ("Cough Syrup (Child)", "Baby care", "Safe cough relief formulated for children.", "120"),
    ("Bandage Roll", "First aid", "Sterile bandage for minor wounds.", "60"),
    ("Baby Multivitamin Drops", "Baby care", "Daily vitamin support for infants.", "420"),
]


class Command(BaseCommand):
    help = "Seed demo users and medicines."

    def handle(self, *args, **options):
        accounts = [
            ("admin@matrinest.local", "Clinic Admin", User.Role.ADMIN, ""),
            ("dr.farzana@matrinest.local", "Dr. Farzana Karim", User.Role.DOCTOR, "Gynecologist"),
            ("dr.saswata@matrinest.local", "Dr. Saswata Roy", User.Role.DOCTOR, "Pediatrician"),
            ("nisa@matrinest.local", "Nisa", User.Role.PATIENT, ""),
        ]
        for email, name, role, spec in accounts:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"username": name, "role": role, "specialization": spec},
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                if role == User.Role.ADMIN:
                    user.is_staff = True
                    user.is_superuser = True
                user.save()
                self.stdout.write(f"Created {role}: {email}")

        for name, category, description, price in MEDICINES:
            _, created = Medicine.objects.get_or_create(
                name=name,
                defaults={"category": category, "description": description, "price": Decimal(price)},
            )
            if created:
                self.stdout.write(f"Added medicine: {name}")

        self.stdout.write(self.style.SUCCESS(f"Done. Demo password: {DEMO_PASSWORD}"))
