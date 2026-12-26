from django import forms
from django.contrib.auth import password_validation

from .models import User


class SignUpForm(forms.Form):
    username = forms.CharField(label="Your name", max_length=150)
    email = forms.EmailField(label="Email")
    role = forms.ChoiceField(
        label="I am a",
        choices=[(User.Role.PATIENT, "Patient"), (User.Role.DOCTOR, "Doctor")],
        initial=User.Role.PATIENT,
    )
    specialization = forms.CharField(
        label="Specialization (doctors)", max_length=60, required=False
    )
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm password", widget=forms.PasswordInput)

    def clean_email(self):
        email = User.objects.normalize_email(self.cleaned_data["email"]).lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        data = super().clean()
        p1, p2 = data.get("password1"), data.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "The two passwords do not match.")
        if p1:
            try:
                password_validation.validate_password(p1)
            except forms.ValidationError as exc:
                self.add_error("password1", exc)
        if data.get("role") == User.Role.DOCTOR and not data.get("specialization"):
            self.add_error("specialization", "Doctors need to add a specialization.")
        return data

    def save(self):
        return User.objects.create_user(
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password1"],
            username=self.cleaned_data["username"],
            role=self.cleaned_data["role"],
            specialization=self.cleaned_data["specialization"],
        )


class LoginForm(forms.Form):
    email = forms.EmailField(label="Email")
    password = forms.CharField(label="Password", widget=forms.PasswordInput)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "phone", "address", "bio", "specialization"]
        labels = {"username": "Your name", "specialization": "Specialization (doctors)"}
        widgets = {"bio": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.is_doctor:
            del self.fields["specialization"]
