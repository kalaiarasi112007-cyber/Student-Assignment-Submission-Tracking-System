
from django.db import models
from accounts.models import User


# =====================================
# ASSIGNMENT MODEL
# =====================================

class Assignment(models.Model):

    title = models.CharField(max_length=200)

    description = models.TextField()

    faculty = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'FACULTY'}
    )

    deadline = models.DateTimeField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# =====================================
# SUBMISSION MODEL
# =====================================

class Submission(models.Model):

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE
    )

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    submitted_file = models.FileField(
        upload_to='submissions/'
    )

    submitted_at = models.DateTimeField(
        auto_now_add=True
    )

    status = models.CharField(
        max_length=20,
        default='Submitted'
    )

    marks = models.FloatField(
        null=True,
        blank=True
    )

    feedback = models.TextField(
        blank=True
    )

    def __str__(self):
        return self.student.email + " - " + self.assignment.title


# =====================================
# NOTIFICATION MODEL
# =====================================

class Notification(models.Model):

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    message = models.CharField(
        max_length=255
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    is_read = models.BooleanField(
        default=False
    )

    def __str__(self):
        return self.student.email + " - " + self.message


# =====================================
# EMAIL LOG MODEL
# =====================================

class EmailLog(models.Model):

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE
    )

    subject = models.CharField(
        max_length=255
    )

    message = models.TextField()

    recipient_email = models.EmailField()

    status = models.CharField(
        max_length=30,
        default='Console Logged'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.recipient_email + " - " + self.subject
