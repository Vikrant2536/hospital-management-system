# MediCare — Hospital Management System (Django)

A role-based hospital management system built with Django. Supports four
roles — **Admin**, **Doctor**, **Receptionist**, and **Patient** — each with
its own dashboard and permissions.

## Features

- Custom `User` model with roles (`accounts` app)
- Patient self-registration; admin creates Doctor/Receptionist/Admin accounts
- Doctor directory with departments, specialization, fees, availability
- Patient profiles (DOB, blood group, allergies, emergency contact)
- Appointment booking, status workflow (Pending → Confirmed → Completed / Cancelled)
- Medical records tied to a patient, doctor, and appointment
- Role-based dashboards and access control (`accounts/decorators.py`)
- Django admin panel for full CRUD across all models
- Bootstrap 5 UI (via CDN, no build step needed)

## Project layout

```
hospital_management_system/
├── hms/                # project settings, root urls
├── accounts/           # custom User model, auth, dashboards
├── doctors/            # Doctor, Department
├── patients/           # Patient, MedicalRecord
├── appointments/       # Appointment booking & status
├── templates/          # Bootstrap-based templates
├── static/css/
└── manage.py
```

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit `http://127.0.0.1:8000/`.

- `/admin/` — Django admin (log in with your superuser)
- `/` — public home page
- `/accounts/register/` — patient self sign-up
- `/accounts/login/` — login for all roles
- `/accounts/staff/create/` — admin-only: create Doctor/Receptionist/Admin accounts
- `/doctors/` — public doctor directory
- `/appointments/book/` — patients book appointments
- `/appointments/` — staff view/manage all appointments
- `/patients/` — staff view patient list & medical records

## Roles at a glance

| Role | Can do |
|---|---|
| **Admin** (superuser or `role=ADMIN`) | Everything: manage departments, create staff, view all appointments/patients, Django admin |
| **Doctor** | See their own appointments, update status, add medical records for patients, edit their professional profile |
| **Receptionist** | View/manage all appointments and patients (no staff creation) |
| **Patient** | Book/cancel appointments, edit their health profile, view their own medical records |

## Notes for production

- Set `DJANGO_SECRET_KEY` and `DJANGO_DEBUG=False` as environment variables.
- Swap the SQLite `DATABASES` config in `hms/settings.py` for Postgres/MySQL.
- Set `ALLOWED_HOSTS` to your real domain(s).
- Run `python manage.py collectstatic` before deploying behind a real web server.
- Consider adding email notifications for appointment confirmations and a
  proper time-slot/availability conflict check on booking.

## Suggested next steps

- Add doctor time-slot conflict validation when booking
- Email/SMS notifications on status changes
- Billing/invoicing app
- REST API (Django REST Framework) for a mobile front-end
- Search/filtering with django-filter, pagination on long lists
