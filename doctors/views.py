from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from accounts.models import User
from .models import Doctor, Department
from .forms import DoctorProfileForm, DepartmentForm


def doctor_list(request):
    """Public directory of active doctors, filterable by department."""
    doctors = Doctor.objects.filter(is_active=True).select_related('user', 'department')
    department_id = request.GET.get('department')
    if department_id:
        doctors = doctors.filter(department_id=department_id)
    departments = Department.objects.all()
    return render(request, 'doctors/doctor_list.html', {
        'doctors': doctors,
        'departments': departments,
        'selected_department': department_id,
    })


def doctor_detail(request, pk):
    doctor = get_object_or_404(Doctor.objects.select_related('user', 'department'), pk=pk, is_active=True)
    return render(request, 'doctors/doctor_detail.html', {'doctor': doctor})


@role_required(User.Role.DOCTOR)
def my_profile_edit(request):
    doctor = get_object_or_404(Doctor, user=request.user)
    if request.method == 'POST':
        form = DoctorProfileForm(request.POST, instance=doctor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:dashboard')
    else:
        form = DoctorProfileForm(instance=doctor)
    return render(request, 'doctors/doctor_form.html', {'form': form})


@role_required(User.Role.ADMIN)
def department_list(request):
    departments = Department.objects.all()
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department added.')
            return redirect('doctors:department_list')
    else:
        form = DepartmentForm()
    return render(request, 'doctors/department_list.html', {'departments': departments, 'form': form})
