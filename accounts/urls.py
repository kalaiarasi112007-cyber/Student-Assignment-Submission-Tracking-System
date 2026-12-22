
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [

    # Registration
    path('register/', views.register, name='register'),

    # Login / Logout
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Profile
    path('profile/', views.edit_profile, name='edit_profile'),

    # Forgot Password
    path(
        'forgot-password/',
        auth_views.PasswordResetView.as_view(
            template_name='accounts/password_reset.html',
            email_template_name='accounts/password_reset_email.html',
            subject_template_name='accounts/password_reset_subject.txt',
            success_url='/reset-password-sent/'
        ),
        name='password_reset'
    ),

    # Password Reset Email Sent
    path(
        'reset-password-sent/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='accounts/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    # Enter New Password
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='accounts/password_reset_confirm.html',
            success_url='/reset-password-complete/'
        ),
        name='password_reset_confirm'
    ),

    # Password Reset Complete
    path(
        'reset-password-complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='accounts/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),
]
