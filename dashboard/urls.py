from django.urls import path
from . import views

urlpatterns = [
    path('student/', views.student_dashboard, name='student_dashboard'),

    path('faculty/', views.faculty_dashboard, name='faculty_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-users/', views.admin_user_management, name='admin_user_management'),

path('toggle-user/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),

    path(
        'notifications/read/',
        views.mark_notifications_read,
        name='mark_notifications_read'
    ),
    path(
    'admin-assignments/',
    views.admin_assignment_management,
    name='admin_assignment_management'
),

path(
    'admin-delete-assignment/<int:assignment_id>/',
    views.admin_delete_assignment,
    name='admin_delete_assignment'
),
path(
    'admin-students/',
    views.admin_student_details,
    name='admin_student_details'
),

path(
    'admin-faculty/',
    views.admin_faculty_details,
    name='admin_faculty_details'
),
path(
    'admin-student-history/<int:student_id>/',
    views.admin_student_history,
    name='admin_student_history'
),
path(
    'admin-faculty-performance/',
    views.admin_faculty_performance,
    name='admin_faculty_performance'
),
path(
    'admin-export-excel/',
    views.admin_export_excel,
    name='admin_export_excel'
),
path(
    'faculty/students/',
    views.faculty_student_list,
    name='faculty_student_list'
),
]