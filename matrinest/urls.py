from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from users import views as user_views
from myapp import views as app_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", app_views.landing, name="landing"),
    path("about/", app_views.about, name="about"),
    path("help/", app_views.help_page, name="help"),
    path("signup/", user_views.signup_view, name="signup"),
    path("login/", user_views.login_view, name="login"),
    path("logout/", user_views.logout_view, name="logout"),
    path("profile/", user_views.profile_view, name="profile"),
    path("dashboard/", app_views.dashboard, name="dashboard"),
    path("appointments/", app_views.appointments, name="appointments"),
    path("appointments/<int:pk>/cancel/", app_views.cancel_appointment, name="cancel_appointment"),
    path("doctor/appointments/", app_views.doctor_appointments, name="doctor_appointments"),
    path("doctor/appointments/<int:pk>/status/", app_views.update_appointment_status, name="update_appointment_status"),
    path("health/", app_views.health, name="health"),
    path("health/<int:pk>/delete/", app_views.delete_health_entry, name="delete_health_entry"),
    path("mental/", app_views.mental, name="mental"),
    path("emergency/", app_views.emergency, name="emergency"),
    path("ambulance/", app_views.ambulance, name="ambulance"),
    path("nurse/", app_views.nurse, name="nurse"),
    path("medicines/", app_views.medicine_list, name="medicine_list"),
    path("medicines/add/", app_views.medicine_create, name="medicine_create"),
    path("medicines/<int:pk>/", app_views.medicine_detail, name="medicine_detail"),
    path("medicines/<int:pk>/edit/", app_views.medicine_update, name="medicine_update"),
    path("medicines/<int:pk>/delete/", app_views.medicine_delete, name="medicine_delete"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
