
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .forms import (
    StudentRegistrationForm,
    FacultyRegistrationForm,
    ProfileForm
)

from .models import User


# Student / Faculty Registration
def register(request):

    role = request.GET.get('role') or request.POST.get('role')

    if role not in ['STUDENT', 'FACULTY']:

        messages.error(
            request,
            'Please select Student or Faculty registration.'
        )

        return redirect('login')

    FormClass = (
        StudentRegistrationForm
        if role == 'STUDENT'
        else FacultyRegistrationForm
    )

    if request.method == 'POST':

        form = FormClass(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                f'{role.title()} registration successful! Please login.'
            )

            return redirect('login')

        else:

            messages.error(
                request,
                'Registration failed. Please check the errors below.'
            )

    else:

        form = FormClass()

    return render(
        request,
        'accounts/register.html',
        {
            'form': form,
            'role': role
        }
    )


# Role-Based Login
def user_login(request):

    if request.method == 'POST':

        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        selected_role = request.POST.get('role', '').upper()

        if not email or not password:

            messages.error(
                request,
                'Please enter your email and password.'
            )

            return render(
                request,
                'accounts/login.html'
            )

        if selected_role not in ['STUDENT', 'FACULTY']:

            messages.error(
                request,
                'Please select Student or Faculty login.'
            )

            return render(
                request,
                'accounts/login.html'
            )

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is None:

            if User.objects.filter(email=email).exists():

                messages.error(
                    request,
                    'Incorrect password. Please try again.'
                )

            else:

                messages.error(
                    request,
                    'No account found with this email address.'
                )

            return render(
                request,
                'accounts/login.html'
            )

        if not user.is_active:

            messages.error(
                request,
                'Your account is inactive. Please contact the administrator.'
            )

            return render(
                request,
                'accounts/login.html'
            )

        # Admin Login
        if user.is_superuser:

            login(request, user)

            return redirect('admin_dashboard')

        # Role Check
        if user.role != selected_role:

            messages.error(
                request,
                f'This account is not registered as {selected_role.title()}. '
                f'Please select the correct login option.'
            )

            return render(
                request,
                'accounts/login.html'
            )

        login(request, user)

        if user.role == 'FACULTY':

            return redirect('faculty_dashboard')

        elif user.role == 'STUDENT':

            return redirect('student_dashboard')

    return render(
        request,
        'accounts/login.html'
    )


# User Logout
def user_logout(request):

    logout(request)

    messages.success(
        request,
        'You have logged out successfully.'
    )

    return redirect('login')


# Edit Profile
@login_required(login_url='login')
def edit_profile(request):

    if request.method == 'POST':

        form = ProfileForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Profile updated successfully!'
            )

            return redirect('edit_profile')

    else:

        form = ProfileForm(
            instance=request.user
        )

    return render(
        request,
        'accounts/edit_profile.html',
        {
            'form': form
        }
    )
