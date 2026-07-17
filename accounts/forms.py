from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class PatientSignUpForm(UserCreationForm):
    """Public self-registration form. Always creates a PATIENT-role account."""

    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    phone_number = forms.CharField(required=False)

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'phone_number', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.PATIENT
        user.email = self.cleaned_data['email']
        user.phone_number = self.cleaned_data.get('phone_number', '')
        if commit:
            user.save()
        return user


class StaffCreationForm(UserCreationForm):
    """Used by admins to create Doctor/Receptionist/Admin accounts."""

    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    phone_number = forms.CharField(required=False)
    role = forms.ChoiceField(choices=[
        (User.Role.DOCTOR, 'Doctor'),
        (User.Role.RECEPTIONIST, 'Receptionist'),
        (User.Role.ADMIN, 'Administrator'),
    ])

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'phone_number', 'role', 'password1', 'password2')


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone_number')
