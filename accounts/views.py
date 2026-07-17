from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from .forms import PatientSignUpForm, StaffCreationForm, ProfileUpdateForm
from .models import User
from .decorators import role_required


def register(request):
    """Public sign-up — always creates a patient account."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = PatientSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create the linked Patient profile automatically.
            from patients.models import Patient
            Patient.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, 'Welcome! Your patient account has been created.')
            return redirect('accounts:dashboard')
    else:
        form = PatientSignUpForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def dashboard(request):
    """Routes each role to its own dashboard template with relevant data."""
    user = request.user

    if user.is_superuser or user.role == User.Role.ADMIN:
        from doctors.models import Doctor
        from patients.models import Patient
        from appointments.models import Appointment
        context = {
            'doctor_count': Doctor.objects.count(),
            'patient_count': Patient.objects.count(),
            'appointment_count': Appointment.objects.count(),
            'pending_appointments': Appointment.objects.filter(status=Appointment.Status.PENDING).count(),
            'recent_appointments': Appointment.objects.select_related('patient__user', 'doctor__user').order_by('-created_at')[:10],
        }
        return render(request, 'accounts/dashboard_admin.html', context)

    if user.role == User.Role.DOCTOR:
        from appointments.models import Appointment
        doctor = getattr(user, 'doctor_profile', None)
        appts = Appointment.objects.filter(doctor=doctor).select_related('patient__user').order_by('appointment_date', 'appointment_time') if doctor else []
        context = {
            'doctor': doctor,
            'appointments': appts,
            'upcoming_count': appts.filter(status=Appointment.Status.CONFIRMED).count() if doctor else 0,
        }
        return render(request, 'accounts/dashboard_doctor.html', context)

    if user.role == User.Role.RECEPTIONIST:
        from appointments.models import Appointment
        context = {
            'appointments': Appointment.objects.select_related('patient__user', 'doctor__user').order_by('-created_at')[:20],
        }
        return render(request, 'accounts/dashboard_admin.html', context)

    # Default: patient
    from appointments.models import Appointment
    patient = getattr(user, 'patient_profile', None)
    appts = Appointment.objects.filter(patient=patient).select_related('doctor__user').order_by('-appointment_date') if patient else []
    context = {
        'patient': patient,
        'appointments': appts,
    }
    return render(request, 'accounts/dashboard_patient.html', context)


@role_required(User.Role.ADMIN)
def staff_create(request):
    if request.method == 'POST':
        form = StaffCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = form.cleaned_data['role']
            user.email = form.cleaned_data['email']
            user.phone_number = form.cleaned_data.get('phone_number', '')
            user.is_staff = user.role in (User.Role.ADMIN, User.Role.RECEPTIONIST)
            user.save()

            if user.role == User.Role.DOCTOR:
                from doctors.models import Doctor
                Doctor.objects.get_or_create(user=user)

            messages.success(request, f'{user.get_role_display()} account created for {user.username}.')
            return redirect('accounts:staff_create')
    else:
        form = StaffCreationForm()
    return render(request, 'accounts/staff_create.html', {'form': form})


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})
