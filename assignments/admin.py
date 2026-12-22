
from django.contrib import admin
from .models import Assignment, Submission, Notification


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):

    list_display = ('title', 'faculty', 'deadline', 'created_at')

    search_fields = ('title', 'description')

    list_filter = ('deadline',)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):

    list_display = (
        'assignment',
        'student',
        'submitted_at',
        'status',
        'marks'
    )

    search_fields = ('student__email', 'assignment__title')

    list_filter = ('status', 'submitted_at')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'message',
        'created_at',
        'is_read'
    )

    search_fields = ('student__email', 'message')

    list_filter = ('is_read', 'created_at')
