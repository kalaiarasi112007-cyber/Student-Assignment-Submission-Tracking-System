from django.urls import path
from . import views

urlpatterns = [

    # Create Assignment
    path('create/', views.create_assignment, name='create_assignment'),

    # Student Submit Assignment
    path('submit/<int:assignment_id>/', views.submit_assignment, name='submit_assignment'),

    # Faculty View Submissions
    path('submissions/', views.view_submissions, name='view_submissions'),

    # Faculty Evaluate Submission
    path('evaluate/<int:submission_id>/', views.evaluate_submission, name='evaluate_submission'),

    # Faculty Edit Assignment
    path('edit/<int:assignment_id>/', views.edit_assignment, name='edit_assignment'),

    # Faculty Delete Assignment
    path('delete/<int:assignment_id>/', views.delete_assignment, name='delete_assignment'),

    # Student Marks Report
    path('student-marks-report/', views.student_marks_report, name='student_marks_report'),

    # Student Performance
    path('student-performance/', views.student_performance_report, name='student_performance_report'),

    # Assignment Performance
    path('assignment-performance/', views.assignment_performance_report, name='assignment_performance_report'),

    # Student Email History
    path('email-history/', views.student_email_history, name='student_email_history'),

    # Open Notification
    path(
        'notification/<int:notification_id>/',
        views.open_notification,
        name='open_notification'
    ),

    # Student Notifications Page
    path(
        'notifications/',
        views.student_notifications,
        name='student_notifications'
    ),

    # Mark All Notifications as Read
    path(
        'notifications/mark-all-read/',
        views.mark_all_notifications_read,
        name='mark_all_notifications_read'
    ),
]