from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from accounts.models import User
from .models import Patient, MedicalRecord
from .forms import PatientProfileForm, MedicalRecordForm


@role_required(User.Role.ADMIN, User.Role.DOCTOR, User.Role.RECEPTIONIST)
def patient_list(request):
    query = request.GET.get('q', '')
    patients = Patient.objects.select_related('user').all()
    if query:
        patients = patients.filter(user__first_name__icontains=query) | patients.filter(user__last_name__icontains=query)
    return render(request, 'patients/patient_list.html', {'patients': patients, 'query': query})


@role_required(User.Role.ADMIN, User.Role.DOCTOR, User.Role.RECEPTIONIST)
def patient_detail(request, pk):
    patient = get_object_or_404(Patient.objects.select_related('user'), pk=pk)
    records = patient.medical_records.select_related('doctor__user').all()

    form = None
    if request.user.role == User.Role.DOCTOR:
        if request.method == 'POST':
            form = MedicalRecordForm(request.POST)
            if form.is_valid():
                record = form.save(commit=False)
                record.patient = patient
                record.doctor = getattr(request.user, 'doctor_profile', None)
                record.save()
                messages.success(request, 'Medical record added.')
                return redirect('patients:patient_detail', pk=pk)
        else:
            form = MedicalRecordForm()

    return render(request, 'patients/patient_detail.html', {
        'patient': patient, 'records': records, 'form': form,
    })


@role_required(User.Role.PATIENT)
def my_profile_edit(request):
    patient = get_object_or_404(Patient, user=request.user)
    if request.method == 'POST':
        form = PatientProfileForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:dashboard')
    else:
        form = PatientProfileForm(instance=patient)
    return render(request, 'patients/patient_form.html', {'form': form})


@role_required(User.Role.PATIENT)
def my_records(request):
    patient = get_object_or_404(Patient, user=request.user)
    records = patient.medical_records.select_related('doctor__user').all()
    return render(request, 'patients/my_records.html', {'records': records})
