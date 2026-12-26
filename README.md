# 🌸 MatriNest – Maternal & Child Healthcare Platform

> **A Safe Nest for Every Mother and Child**

MatriNest is a **full-stack healthcare web application** built with **Django** that provides a centralized platform for maternal and child healthcare services. It brings together essential healthcare features—including appointment booking, health tracking, emergency support, medicine management, and mental wellness—into a single secure and user-friendly system.

The platform is designed using **Role-Based Access Control (RBAC)** and supports three types of users:

- 👩 Patients
- 👨‍⚕️ Doctors
- 👨‍💼 Administrators

MatriNest focuses on delivering a seamless healthcare experience while ensuring **secure authentication**, **data privacy**, and **efficient healthcare management**.

---

## 🔗 Live Links

- **Full app (Django backend + database):** https://matrinest.onrender.com
- **Frontend preview (static pages, hosted on Vercel):**
  - https://matrinest-pregnancy-care-platform-git-main-tanjina-nisa1.vercel.app/
  - https://matrinest-pregnancy-care-platform-mde2np4k9-tanjina-nisa1.vercel.app/

> The Vercel site only shows the HTML pages. Forms and logins work only on the Render app, because they need the Django backend.

---

## ✨ Features

### 👩 Patient
- Secure Registration & Login
- Book Doctor Appointments
- Appointment History
- Personal Health Tracking
- Medicine Corner
- Mental Wellness Support
- Ambulance Booking
- Emergency SOS
- Nurse Hiring
- Profile Management

### 👨‍⚕️ Doctor
- Secure Login
- View Appointment Requests
- Appointment Dashboard
- Profile Management

### 👨‍💼 Administrator
- Django Admin Dashboard
- User Management
- Medicine Management (CRUD)
- Appointment Monitoring
- Full System Administration

---

## 🔒 Security

- Email Authentication
- Role-Based Access Control (RBAC)
- Custom Django User Model
- Protected Views
- Secure Session Management
- User-Specific Health Records

---

## 🏥 Modules

- Authentication
- User Profile
- Appointment Management
- Medicine Corner
- Health Tracking
- Mental Wellness
- Emergency SOS
- Ambulance Service
- Nurse Hiring

---

## 🛠️ Tech Stack

### Backend
- Python
- Django
- SQLite

### Frontend
- HTML5
- CSS3
- Django Templates

### Tools
- Git
- GitHub
- VS Code
- Pillow

---

## 📂 Project Structure

```text
matrinest-pregnancy-care-platform/
├── manage.py
├── requirements.txt
├── build.sh              # Render build step
├── render.yaml           # Render blueprint
├── Procfile              # gunicorn start command
├── matrinest/            # project settings, root URLs, WSGI
├── users/                # custom email-login User model, roles, signup/login/profile
├── myapp/                # medicines, appointments, health, mood, SOS, ambulance, nurse
│   └── management/commands/seed_demo.py
├── templates/            # Django templates (base layout + every page)
├── static/css/           # style.css (original design) + app.css
└── Matrinest_Static_Preview/   # original static HTML mockups, kept for reference
```

---

## ⚙️ Installation

```bash
git clone https://github.com/tanjina-nisa/matrinest-pregnancy-care-platform.git
cd matrinest-pregnancy-care-platform

python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt

python manage.py migrate
python manage.py seed_demo          # optional: demo accounts and medicines
python manage.py createsuperuser    # or use the admin account from seed_demo
python manage.py runserver
```

Open:

```
http://127.0.0.1:8000/
```

Admin Panel:

```
http://127.0.0.1:8000/admin/
```

Demo accounts (after `seed_demo`, password `DemoPass123!`):

| Role    | Email                          |
|---------|--------------------------------|
| Patient | nisa@matrinest.local           |
| Doctor  | dr.farzana@matrinest.local     |
| Admin   | admin@matrinest.local          |

Run the tests with `python manage.py test`.

### Deploying on Render

1. Push this repo to GitHub, then in Render choose **New → Blueprint** and select the repo. `render.yaml` sets the build and start commands.
2. Set `DJANGO_ALLOWED_HOSTS` if you use a custom domain. Render's own hostname is picked up automatically.
3. Optional: add a Render Postgres database and set `DATABASE_URL`. Without it the app uses SQLite, which is reset on each deploy on Render's free tier.
4. Uploaded medicine images are stored on the local disk, so they also reset on redeploy. Use object storage for production images.

---

## 📸 Screenshots

> Add screenshots here:

- Landing Page
- Login & Registration
- Dashboard
- Appointment Booking
- Medicine Corner
- Health Tracking
- Emergency SOS
- User Profile
- Admin Dashboard

---

## 🌟 Highlights

- Full-Stack Django Application
- Role-Based Authentication
- Clean MVT Architecture
- Responsive UI
- Secure Data Management
- CRUD Operations
- Healthcare-Focused Solution
- Modular & Scalable Design

---

## 🚀 Future Improvements

- Online Payment Integration
- Email Verification
- Password Reset
- Push Notifications
- AI-Based Health Risk Prediction
- Baby Growth Tracking
- Vaccination Reminder System
- REST API
- Mobile Application
- PostgreSQL Support

---

## 👨‍💻 Team Trinity

- **Tanjina Akter Nisa**
- **Md. Daudul Islam**
- **Saswata Ghosal**

**Department of Computer Science & Engineering**  
**University of Asia Pacific**

---

## 📄 License

This project was developed for **academic and educational purposes**.

---

## ⭐ Support

If you found this project useful, please consider **starring ⭐ the repository**.

Your support helps others discover the project and encourages further development.
