
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class StudentRegistrationForm(UserCreationForm):

    class Meta:
        model = User
        fields = ['full_name', 'email']

    def save(self, commit=True):

        user = super().save(commit=False)

        user.role = 'STUDENT'
        user.is_staff = False
        user.is_superuser = False

        if commit:
            user.save()

        return user


class FacultyRegistrationForm(UserCreationForm):

    class Meta:
        model = User
        fields = ['full_name', 'email']

    def save(self, commit=True):

        user = super().save(commit=False)

        user.role = 'FACULTY'
        user.is_staff = False
        user.is_superuser = False

        if commit:
            user.save()

        return user


class ProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = ['full_name', 'email']
