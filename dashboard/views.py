
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Avg
from django.utils import timezone
from django.contrib import messages
from django.http import HttpResponse

from assignments.models import Assignment, Submission, Notification
from accounts.models import User

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


# =====================================
# STUDENT DASHBOARD
# =====================================

@login_required(login_url='login')
def student_dashboard(request):

    if request.user.role != 'STUDENT':
        return redirect('login')

    search_query = request.GET.get('search', '').strip()

    # All Assignments
    all_assignments = Assignment.objects.all().order_by('-created_at')

    assignments = all_assignments

    if search_query:
        assignments = assignments.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Student Submissions
    submissions = Submission.objects.filter(
        student=request.user
    ).select_related(
        'assignment',
        'assignment__faculty'
    ).order_by('-submitted_at')

    # Student Notifications
    all_notifications = Notification.objects.filter(
        student=request.user
    ).order_by('-created_at')

    recent_notifications = all_notifications[:3]

    unread_count = all_notifications.filter(
        is_read=False
    ).count()

    # Submitted Assignment IDs
    submitted_assignment_ids = submissions.values_list(
        'assignment_id',
        flat=True
    )

    # Total Assignments
    total_assignments = all_assignments.count()

    # Submitted Count
    submitted_count = submissions.values(
        'assignment_id'
    ).distinct().count()

    # Pending Count
    pending_count = max(
        total_assignments - submitted_count,
        0
    )

    # Evaluated Count
    evaluated_count = submissions.filter(
        status='Evaluated'
    ).count()

    # Progress Percentage
    progress_percent = 0

    if total_assignments > 0:
        progress_percent = round(
            (submitted_count / total_assignments) * 100
        )

    # Recent Assignments
    recent_assignments = assignments[:2]

    return render(
        request,
        'accounts/student_dashboard.html',
        {
            'assignments': assignments,
            'recent_assignments': recent_assignments,
            'submissions': submissions,
            'notifications': recent_notifications,
            'unread_count': unread_count,
            'search_query': search_query,
            'submitted_assignment_ids': submitted_assignment_ids,
            'now': timezone.now(),
            'total_assignments': total_assignments,
            'submitted_count': submitted_count,
            'pending_count': pending_count,
            'evaluated_count': evaluated_count,
            'progress_percent': progress_percent,
        }
    )


# =====================================
# FACULTY DASHBOARD
# =====================================

@login_required(login_url='login')
def faculty_dashboard(request):

    if request.user.role != 'FACULTY':
        return redirect('login')

    # Faculty Assignments
    assignments = Assignment.objects.filter(
        faculty=request.user
    ).order_by('-created_at')

    # All Active Students
    students = User.objects.filter(
        role='STUDENT',
        is_active=True
    ).order_by('full_name')

    # Faculty Submissions
    submissions = Submission.objects.filter(
        assignment__faculty=request.user
    ).select_related(
        'student',
        'assignment'
    )

    # Assignment Statistics
    total_assignments = assignments.count()
    total_submissions = submissions.count()

    evaluated_submissions = submissions.filter(
        status='Evaluated'
    ).count()

    pending_submissions = submissions.exclude(
        status='Evaluated'
    ).count()

    average_marks = submissions.filter(
        marks__isnull=False
    ).aggregate(
        Avg('marks')
    )['marks__avg']

    # Students who submitted at least one faculty assignment
    submitted_student_ids = submissions.values_list(
        'student_id',
        flat=True
    ).distinct()

    submitted_students = students.filter(
        id__in=submitted_student_ids
    )

    # Students who have not submitted any faculty assignment
    not_submitted_students = students.exclude(
        id__in=submitted_student_ids
    )

    # Assignment-wise Student Tracking
    assignment_reports = []

    total_students = students.count()

    for assignment in assignments:

        assignment_submissions = Submission.objects.filter(
            assignment=assignment
        )

        submitted_ids = assignment_submissions.values_list(
            'student_id',
            flat=True
        ).distinct()

        assignment_submitted_students = students.filter(
            id__in=submitted_ids
        )

        assignment_pending_students = students.exclude(
            id__in=submitted_ids
        )

        assignment_reports.append({
            'assignment': assignment,
            'total_students': total_students,
            'submitted_count': assignment_submitted_students.count(),
            'pending_count': assignment_pending_students.count(),
            'submitted_students': assignment_submitted_students,
            'pending_students': assignment_pending_students,
        })

    return render(
        request,
        'accounts/faculty_dashboard.html',
        {
            'assignments': assignments,

            # Assignment Statistics
            'total_assignments': total_assignments,
            'total_submissions': total_submissions,
            'evaluated_submissions': evaluated_submissions,
            'pending_submissions': pending_submissions,
            'average_marks': average_marks,

            # Student Overview
            'total_students': total_students,
            'submitted_students': submitted_students,
            'not_submitted_students': not_submitted_students,
            'students_submitted_count': submitted_students.count(),
            'students_not_submitted_count': not_submitted_students.count(),

            # Assignment-wise Tracking
            'assignment_reports': assignment_reports,
        }
    )


# =====================================
# MARK NOTIFICATIONS AS READ
# =====================================

@login_required(login_url='login')
def mark_notifications_read(request):

    if request.user.role != 'STUDENT':
        return redirect('login')

    if request.method == 'POST':

        Notification.objects.filter(
            student=request.user,
            is_read=False
        ).update(
            is_read=True
        )

    return redirect('student_dashboard')


# =====================================
# ADMIN DASHBOARD
# =====================================

@login_required(login_url='login')
def admin_dashboard(request):

    if not request.user.is_superuser:
        return redirect('login')

    total_students = User.objects.filter(
        role='STUDENT'
    ).count()

    total_faculty = User.objects.filter(
        role='FACULTY'
    ).count()

    total_assignments = Assignment.objects.count()
    total_submissions = Submission.objects.count()

    evaluated_submissions = Submission.objects.filter(
        status='Evaluated'
    ).count()

    pending_submissions = Submission.objects.exclude(
        status='Evaluated'
    ).count()

    return render(
        request,
        'accounts/admin_dashboard.html',
        {
            'total_students': total_students,
            'total_faculty': total_faculty,
            'total_assignments': total_assignments,
            'total_submissions': total_submissions,
            'evaluated_submissions': evaluated_submissions,
            'pending_submissions': pending_submissions,
        }
    )


# =====================================
# ADMIN USER MANAGEMENT
# =====================================

@login_required(login_url='login')
def admin_user_management(request):

    if not request.user.is_superuser:
        return redirect('login')

    students = User.objects.filter(
        role='STUDENT'
    ).order_by('full_name')

    faculties = User.objects.filter(
        role='FACULTY'
    ).order_by('full_name')

    return render(
        request,
        'accounts/admin_user_management.html',
        {
            'students': students,
            'faculties': faculties,
        }
    )


# =====================================
# TOGGLE USER STATUS
# =====================================

@login_required(login_url='login')
def toggle_user_status(request, user_id):

    if not request.user.is_superuser:
        return redirect('login')

    if request.method == 'POST':

        user = get_object_or_404(User, id=user_id)

        if user.is_superuser or user.id == request.user.id:
            messages.error(
                request,
                'This account cannot be changed.'
            )
            return redirect('admin_user_management')

        user.is_active = not user.is_active
        user.save()

        if user.is_active:
            messages.success(
                request,
                'Account activated successfully.'
            )
        else:
            messages.success(
                request,
                'Account deactivated successfully.'
            )

    return redirect('admin_user_management')


# =====================================
# ADMIN ASSIGNMENT MANAGEMENT
# =====================================

@login_required(login_url='login')
def admin_assignment_management(request):

    if not request.user.is_superuser:
        return redirect('login')

    search_query = request.GET.get('search', '').strip()

    assignments = Assignment.objects.select_related(
        'faculty'
    ).order_by('-created_at')

    if search_query:
        assignments = assignments.filter(
            Q(title__icontains=search_query) |
            Q(faculty__full_name__icontains=search_query)
        )

    return render(
        request,
        'accounts/admin_assignment_management.html',
        {
            'assignments': assignments,
            'search_query': search_query,
        }
    )


# =====================================
# ADMIN DELETE ASSIGNMENT
# =====================================

@login_required(login_url='login')
def admin_delete_assignment(request, assignment_id):

    if not request.user.is_superuser:
        return redirect('login')

    if request.method == 'POST':

        assignment = get_object_or_404(
            Assignment,
            id=assignment_id
        )

        assignment.delete()

        messages.success(
            request,
            'Assignment deleted successfully.'
        )

    return redirect('admin_assignment_management')


# =====================================
# ADMIN STUDENT DETAILS
# =====================================

@login_required(login_url='login')
def admin_student_details(request):

    if not request.user.is_superuser:
        return redirect('login')

    search_query = request.GET.get('search', '').strip()

    students = User.objects.filter(
        role='STUDENT'
    ).order_by('full_name')

    if search_query:
        students = students.filter(
            Q(full_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    return render(
        request,
        'accounts/admin_student_details.html',
        {
            'students': students,
            'search_query': search_query,
        }
    )


# =====================================
# ADMIN FACULTY DETAILS
# =====================================

@login_required(login_url='login')
def admin_faculty_details(request):

    if not request.user.is_superuser:
        return redirect('login')

    search_query = request.GET.get('search', '').strip()

    faculties = User.objects.filter(
        role='FACULTY'
    ).order_by('full_name')

    if search_query:
        faculties = faculties.filter(
            Q(full_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    return render(
        request,
        'accounts/admin_faculty_details.html',
        {
            'faculties': faculties,
            'search_query': search_query,
        }
    )


# =====================================
# ADMIN STUDENT ASSIGNMENT HISTORY
# =====================================

@login_required(login_url='login')
def admin_student_history(request, student_id):

    if not request.user.is_superuser:
        return redirect('login')

    student = get_object_or_404(
        User,
        id=student_id,
        role='STUDENT'
    )

    submissions = Submission.objects.filter(
        student=student
    ).select_related(
        'assignment',
        'assignment__faculty'
    ).order_by('-submitted_at')

    return render(
        request,
        'accounts/admin_student_history.html',
        {
            'student': student,
            'submissions': submissions,
        }
    )


# =====================================
# ADMIN FACULTY PERFORMANCE REPORT
# =====================================

@login_required(login_url='login')
def admin_faculty_performance(request):

    if not request.user.is_superuser:
        return redirect('login')

    faculties = User.objects.filter(
        role='FACULTY'
    ).order_by('full_name')

    faculty_reports = []

    for faculty in faculties:

        assignments = Assignment.objects.filter(
            faculty=faculty
        )

        submissions = Submission.objects.filter(
            assignment__faculty=faculty
        )

        total_assignments = assignments.count()
        total_submissions = submissions.count()

        evaluated = submissions.filter(
            status='Evaluated'
        ).count()

        pending = total_submissions - evaluated

        average_marks = submissions.filter(
            marks__isnull=False
        ).aggregate(
            Avg('marks')
        )['marks__avg']

        faculty_reports.append({
            'faculty': faculty,
            'total_assignments': total_assignments,
            'total_submissions': total_submissions,
            'evaluated': evaluated,
            'pending': pending,
            'average_marks': round(
                average_marks, 2
            ) if average_marks is not None else 0,
        })

    return render(
        request,
        'accounts/admin_faculty_performance.html',
        {
            'faculty_reports': faculty_reports,
        }
    )


# =====================================
# ADMIN EXCEL REPORT DOWNLOAD
# =====================================

@login_required(login_url='login')
def admin_export_excel(request):

    if not request.user.is_superuser:
        return redirect('login')

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Assignment Report"

    headers = [
        'Student Name',
        'Student Email',
        'Assignment Title',
        'Faculty Name',
        'Submitted Date',
        'Status',
        'Marks',
        'Feedback'
    ]

    sheet.append(headers)

    # Heading Design
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="2563EB",
            end_color="2563EB",
            fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center")

    # Get All Submissions
    submissions = Submission.objects.select_related(
        'student',
        'assignment',
        'assignment__faculty'
    ).order_by('-submitted_at')

    # Add Submission Details
    for submission in submissions:

        sheet.append([
            submission.student.full_name,
            submission.student.email,
            submission.assignment.title,
            submission.assignment.faculty.full_name,
            submission.submitted_at.strftime('%d-%m-%Y %H:%M'),
            submission.status,
            submission.marks if submission.marks is not None else 'Not Evaluated',
            submission.feedback
        ])

    # Adjust Column Widths
    column_widths = {
        'A': 22,
        'B': 30,
        'C': 30,
        'D': 22,
        'E': 22,
        'F': 18,
        'G': 18,
        'H': 40
    }

    for column, width in column_widths.items():
        sheet.column_dimensions[column].width = width

    # Create Response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename="Assignment_Report.xlsx"'
    )

    workbook.save(response)

    return response
# =====================================
# FACULTY STUDENT LIST
# =====================================

@login_required(login_url='login')
def faculty_student_list(request):

    if request.user.role != 'FACULTY':
        return redirect('login')

    list_type = request.GET.get('type', 'all')

    students = User.objects.filter(
        role='STUDENT',
        is_active=True
    ).order_by('full_name')

    assignments = Assignment.objects.filter(
        faculty=request.user
    )

    if list_type == 'not_submitted':

        if assignments.exists():

            submitted_student_ids = Submission.objects.filter(
                assignment__faculty=request.user
            ).values_list(
                'student_id',
                flat=True
            ).distinct()

            students = students.exclude(
                id__in=submitted_student_ids
            )

        else:
            students = students.none()

        page_title = 'Students Not Submitted'
        page_description = 'Students who have not submitted any of your assignments.'

    else:

        page_title = 'Registered Students'
        page_description = 'All active students registered in the portal.'

    return render(
        request,
        'accounts/faculty_student_list.html',
        {
            'students': students,
            'page_title': page_title,
            'page_description': page_description,
        }
    )