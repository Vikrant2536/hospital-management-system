from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from accounts.models import User
from patients.models import Patient
from .models import Appointment
from .forms import AppointmentBookingForm, AppointmentStatusForm


@role_required(User.Role.PATIENT)
def book_appointment(request):
    patient = get_object_or_404(Patient, user=request.user)
    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = patient
            appointment.save()
            messages.success(request, 'Appointment requested. You will be notified once confirmed.')
            return redirect('accounts:dashboard')
    else:
        form = AppointmentBookingForm()
    return render(request, 'appointments/appointment_form.html', {'form': form})


@role_required(User.Role.ADMIN, User.Role.DOCTOR, User.Role.RECEPTIONIST)
def appointment_list(request):
    appointments = Appointment.objects.select_related('patient__user', 'doctor__user').all()

    if request.user.role == User.Role.DOCTOR:
        doctor = getattr(request.user, 'doctor_profile', None)
        appointments = appointments.filter(doctor=doctor)

    status_filter = request.GET.get('status')
    if status_filter:
        appointments = appointments.filter(status=status_filter)

    return render(request, 'appointments/appointment_list.html', {
        'appointments': appointments,
        'status_choices': Appointment.Status.choices,
        'selected_status': status_filter,
    })


@role_required(User.Role.ADMIN, User.Role.DOCTOR, User.Role.RECEPTIONIST)
def update_status(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)

    # A doctor may only update their own appointments.
    if request.user.role == User.Role.DOCTOR and appointment.doctor.user != request.user:
        messages.error(request, "You can't modify another doctor's appointment.")
        return redirect('appointments:appointment_list')

    if request.method == 'POST':
        form = AppointmentStatusForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Appointment updated.')
            return redirect('appointments:appointment_list')
    else:
        form = AppointmentStatusForm(instance=appointment)
    return render(request, 'appointments/appointment_status_form.html', {'form': form, 'appointment': appointment})


@role_required(User.Role.PATIENT)
def cancel_appointment(request, pk):
    patient = get_object_or_404(Patient, user=request.user)
    appointment = get_object_or_404(Appointment, pk=pk, patient=patient)
    if appointment.status in (Appointment.Status.PENDING, Appointment.Status.CONFIRMED):
        appointment.status = Appointment.Status.CANCELLED
        appointment.save()
        messages.success(request, 'Appointment cancelled.')
    return redirect('accounts:dashboard')
