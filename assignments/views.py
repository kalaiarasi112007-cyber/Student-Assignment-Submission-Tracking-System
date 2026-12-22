
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import HttpResponse
from django.core.mail import send_mail
from django.db.models import Count, Avg, Q
from django.db import models

import io

from accounts.models import User
from .models import Assignment, Submission, Notification, EmailLog
from .forms import AssignmentForm, SubmissionForm, EvaluationForm

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


# =====================================
# FACULTY - CREATE ASSIGNMENT
# =====================================

@login_required(login_url='login')
def create_assignment(request):

    if request.user.role != 'FACULTY':
        return redirect('login')

    if request.method == 'POST':

        form = AssignmentForm(request.POST)

        if form.is_valid():

            assignment = form.save(commit=False)
            assignment.faculty = request.user
            assignment.save()

            students = User.objects.filter(
                role='STUDENT',
                is_active=True
            )

            # Create in-app notifications
            for student in students:

                Notification.objects.create(
                    student=student,
                    assignment=assignment,
                    message=f"New assignment added: {assignment.title}"
                )

            # Create email notifications and history
            for student in students:

                subject = f"New Assignment: {assignment.title}"

                email_message = (
                    f"Hello {student.full_name},\n\n"
                    f"A new assignment has been created.\n\n"
                    f"Assignment: {assignment.title}\n"
                    f"Description: {assignment.description}\n"
                    f"Faculty: {request.user.full_name}\n"
                    f"Deadline: {assignment.deadline}\n\n"
                    f"Please log in to your student dashboard "
                    f"and submit your assignment before the deadline.\n\n"
                    f"Thank you."
                )

                send_mail(
                    subject=subject,
                    message=email_message,
                    from_email=None,
                    recipient_list=[student.email],
                    fail_silently=False
                )

                EmailLog.objects.create(
                    student=student,
                    assignment=assignment,
                    subject=subject,
                    message=email_message,
                    recipient_email=student.email,
                    status='Console Logged'
                )

            messages.success(
                request,
                'Assignment Created Successfully!'
            )

            return redirect('faculty_dashboard')

    else:
        form = AssignmentForm()

    return render(
        request,
        'assignments/create_assignment.html',
        {'form': form}
    )


# =====================================
# STUDENT - SUBMIT ASSIGNMENT
# =====================================

@login_required(login_url='login')
def submit_assignment(request, assignment_id):

    if request.user.role != 'STUDENT':
        return redirect('login')

    assignment = get_object_or_404(
        Assignment,
        id=assignment_id
    )

    if assignment.deadline <= timezone.now():

        messages.error(
            request,
            'Assignment Deadline Expired!'
        )

        return redirect('student_dashboard')

    existing_submission = Submission.objects.filter(
        assignment=assignment,
        student=request.user
    ).exists()

    if existing_submission:

        messages.warning(
            request,
            'You have already submitted this assignment!'
        )

        return redirect('student_dashboard')

    if request.method == 'POST':

        form = SubmissionForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            submission = form.save(commit=False)
            submission.assignment = assignment
            submission.student = request.user
            submission.save()

            messages.success(
                request,
                'Assignment Submitted Successfully!'
            )

            return redirect('student_dashboard')

    else:
        form = SubmissionForm()

    return render(
        request,
        'assignments/submit_assignment.html',
        {
            'form': form,
            'assignment': assignment
        }
    )


# =====================================
# FACULTY - VIEW STUDENT SUBMISSIONS
# =====================================

@login_required(login_url='login')
def view_submissions(request):

    if request.user.role != 'FACULTY':
        return redirect('login')

    submissions = Submission.objects.filter(
        assignment__faculty=request.user
    ).select_related(
        'student',
        'assignment'
    ).order_by('-submitted_at')

    return render(
        request,
        'assignments/view_submissions.html',
        {'submissions': submissions}
    )


# =====================================
# FACULTY - EVALUATE SUBMISSION
# =====================================

@login_required(login_url='login')
def evaluate_submission(request, submission_id):

    if request.user.role != 'FACULTY':
        return redirect('login')

    submission = get_object_or_404(
        Submission,
        id=submission_id,
        assignment__faculty=request.user
    )

    if request.method == 'POST':

        form = EvaluationForm(
            request.POST,
            instance=submission
        )

        if form.is_valid():

            evaluated_submission = form.save(commit=False)
            evaluated_submission.status = 'Evaluated'
            evaluated_submission.save()

            messages.success(
                request,
                'Submission Evaluated Successfully!'
            )

            return redirect('view_submissions')

    else:
        form = EvaluationForm(instance=submission)

    return render(
        request,
        'assignments/evaluate_submission.html',
        {
            'form': form,
            'submission': submission
        }
    )


# =====================================
# FACULTY - EDIT ASSIGNMENT
# =====================================

@login_required(login_url='login')
def edit_assignment(request, assignment_id):

    if request.user.role != 'FACULTY':
        return redirect('login')

    assignment = get_object_or_404(
        Assignment,
        id=assignment_id,
        faculty=request.user
    )

    if request.method == 'POST':

        form = AssignmentForm(
            request.POST,
            instance=assignment
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Assignment Updated Successfully!'
            )

            return redirect('faculty_dashboard')

    else:
        form = AssignmentForm(instance=assignment)

    return render(
        request,
        'assignments/edit_assignment.html',
        {
            'form': form,
            'assignment': assignment
        }
    )


# =====================================
# FACULTY - DELETE ASSIGNMENT
# =====================================

@login_required(login_url='login')
def delete_assignment(request, assignment_id):

    if request.user.role != 'FACULTY':
        return redirect('login')

    assignment = get_object_or_404(
        Assignment,
        id=assignment_id,
        faculty=request.user
    )

    if request.method == 'POST':

        assignment.delete()

        messages.success(
            request,
            'Assignment Deleted Successfully!'
        )

    return redirect('faculty_dashboard')


# =====================================
# STUDENT - PDF MARKS REPORT
# =====================================

@login_required(login_url='login')
def student_marks_report(request):

    if request.user.role != 'STUDENT':
        return redirect('login')

    submissions = Submission.objects.filter(
        student=request.user
    ).select_related(
        'assignment'
    ).order_by('-submitted_at')

    buffer = io.BytesIO()

    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'attachment; filename="Student_Marks_Report.pdf"'
    )

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=40,
        bottomMargin=35
    )

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            "Student Assignment Marks Report",
            styles['Title']
        )
    )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            f"Student Name: {request.user.full_name}",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            f"Email: {request.user.email}",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 20))

    data = [
        [
            'Assignment',
            'Status',
            'Marks',
            'Feedback'
        ]
    ]

    for submission in submissions:

        marks = (
            f"{submission.marks}/100"
            if submission.marks is not None
            else "Not Evaluated"
        )

        data.append([
            Paragraph(
                submission.assignment.title,
                styles['BodyText']
            ),
            submission.status,
            marks,
            Paragraph(
                submission.feedback or "No feedback",
                styles['BodyText']
            )
        ])

    if len(data) == 1:

        data.append([
            'No submissions',
            '-',
            '-',
            '-'
        ])

    table = Table(
        data,
        colWidths=[
            1.7 * inch,
            1.0 * inch,
            0.9 * inch,
            2.5 * inch
        ],
        repeatRows=1
    )

    table.setStyle(
        TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor('#eff6ff')
            ])
        ])
    )

    elements.append(table)

    document.build(elements)

    pdf = buffer.getvalue()
    buffer.close()

    response.write(pdf)

    return response


# =====================================
# FACULTY - STUDENT PERFORMANCE REPORT
# =====================================

@login_required(login_url='login')
def student_performance_report(request):

    if request.user.role != 'FACULTY':
        return redirect('login')

    student_reports = Submission.objects.filter(
        assignment__faculty=request.user
    ).values(
        'student__id',
        'student__full_name',
        'student__email'
    ).annotate(
        total_submissions=Count('id'),
        evaluated_count=Count(
            'id',
            filter=Q(status='Evaluated')
        ),
        average_marks=Avg('marks')
    ).order_by('student__full_name')

    return render(
        request,
        'assignments/student_performance_report.html',
        {
            'student_reports': student_reports
        }
    )


# =====================================
# FACULTY - ASSIGNMENT PERFORMANCE REPORT
# =====================================

@login_required(login_url='login')
def assignment_performance_report(request):

    if request.user.role != 'FACULTY':
        return redirect('login')

    assignments = Assignment.objects.filter(
        faculty=request.user
    ).order_by('-created_at')

    reports = []

    for assignment in assignments:

        submissions = Submission.objects.filter(
            assignment=assignment
        )

        evaluated = submissions.filter(
            marks__isnull=False
        )

        total = submissions.count()
        evaluated_count = evaluated.count()
        pending_count = total - evaluated_count

        average_marks = evaluated.aggregate(
            Avg('marks')
        )['marks__avg']

        highest_marks = evaluated.aggregate(
            models.Max('marks')
        )['marks__max']

        lowest_marks = evaluated.aggregate(
            models.Min('marks')
        )['marks__min']

        passed_count = evaluated.filter(
            marks__gte=40
        ).count()

        pass_percentage = 0

        if evaluated_count > 0:

            pass_percentage = round(
                (passed_count / evaluated_count) * 100,
                2
            )

        reports.append({
            'title': assignment.title,
            'total': total,
            'evaluated': evaluated_count,
            'pending': pending_count,
            'average': average_marks,
            'highest': highest_marks,
            'lowest': lowest_marks,
            'pass_percentage': pass_percentage,
        })

    return render(
        request,
        'assignments/assignment_performance.html',
        {'reports': reports}
    )


# =====================================
# STUDENT - OPEN NOTIFICATION
# =====================================

@login_required(login_url='login')
def open_notification(request, notification_id):

    if request.user.role != 'STUDENT':
        return redirect('login')

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        student=request.user
    )

    notification.is_read = True
    notification.save(update_fields=['is_read'])

    if notification.assignment:

        return redirect(
            'submit_assignment',
            assignment_id=notification.assignment.id
        )

    return redirect('student_dashboard')


# =====================================
# STUDENT - EMAIL HISTORY
# =====================================

@login_required(login_url='login')
def student_email_history(request):

    if request.user.role != 'STUDENT':
        return redirect('login')

    email_history = EmailLog.objects.filter(
        student=request.user
    ).select_related(
        'assignment'
    ).order_by('-created_at')

    return render(
        request,
        'assignments/student_email_history.html',
        {
            'email_history': email_history
        }
    )
# =====================================
# STUDENT - NOTIFICATIONS PAGE
# =====================================

@login_required(login_url='login')
def student_notifications(request):

    if request.user.role != 'STUDENT':
        return redirect('login')

    notifications = Notification.objects.filter(
        student=request.user
    ).order_by('-created_at')

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return render(
        request,
        'assignments/student_notifications.html',
        {
            'notifications': notifications,
            'unread_count': unread_count,
        }
    )


# =====================================
# STUDENT - MARK ALL NOTIFICATIONS AS READ
# =====================================

@login_required(login_url='login')
def mark_all_notifications_read(request):

    if request.user.role != 'STUDENT':
        return redirect('login')

    if request.method == 'POST':

        Notification.objects.filter(
            student=request.user,
            is_read=False
        ).update(is_read=True)

        messages.success(
            request,
            'All notifications marked as read.'
        )

    return redirect('student_notifications')