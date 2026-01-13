"""
Teacher views for managing sessions and attendance
(NO Django auth, demo mode)
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from datetime import datetime, timedelta

def get_teacher_name(request):
    """
    Helper to get teacher name safely from session
    """
    return request.session.get('user_name', 'Demo Teacher')


def teacher_dashboard(request):
    """Teacher dashboard view (no auth required)"""
    
    # Get active sessions from session storage
    active_sessions_list = request.session.get('active_sessions', [])
    
    # Calculate stats based on real sessions
    total_active_sessions = len(active_sessions_list)
    total_students_in_sessions = sum(session.get('total_students', 0) for session in active_sessions_list)
    
    now = datetime.now()
    context = {
        'teacher_name': get_teacher_name(request),
        'active_courses': 3,
        'total_students': 85,
        'today_attendance': 78,
        'active_sessions': total_active_sessions,
        'active_sessions_list': active_sessions_list,
        'recent_activity': [
            {
                'type': 'attendance',
                'title': 'Attendance Marked',
                'description': 'Attendance marked for CS101',
                'time': (now - timedelta(minutes=15)).strftime('%I:%M %p')
            },
            {
                'type': 'session',
                'title': 'Session Created',
                'description': 'New session created for Database Systems',
                'time': (now - timedelta(hours=1)).strftime('%I:%M %p')
            },
            {
                'type': 'student',
                'title': 'Student Added',
                'description': 'New student Emma Johnson enrolled',
                'time': (now - timedelta(days=1)).strftime('Yesterday, %I:%M %p')
            }
        ]
    }

    return render(request, 'teacher/dashboard.html', context)


def create_session(request):
    """Create a new attendance session"""

    courses = [
        {'id': 'cs101', 'code': 'CS101', 'name': 'Computer Science 101', 'student_count': 40},
        {'id': 'cs201', 'code': 'CS201', 'name': 'Database Systems', 'student_count': 32},
        {'id': 'cs301', 'code': 'CS301', 'name': 'Data Structures', 'student_count': 28},
        {'id': 'cs401', 'code': 'CS401', 'name': 'Algorithms', 'student_count': 25},
    ]

    if request.method == 'POST':
        session_name = request.POST.get('session_name', '').strip()
        course_id = request.POST.get('course_id', '').strip()
        duration = request.POST.get('duration', '60')
        auto_end = request.POST.get('auto_end', 'yes')

        if not session_name:
            messages.error(request, "Please enter a session name.")
            return redirect('teacher:create_session')

        if not course_id:
            messages.error(request, "Please select a course.")
            return redirect('teacher:create_session')

        # Handle custom course
        if course_id == 'custom':
            custom_course_code = request.POST.get('custom_course_code', '').strip()
            custom_course_name = request.POST.get('custom_course_name', '').strip()
            
            if not custom_course_code or not custom_course_name:
                messages.error(request, "Please enter both course code and name for custom course.")
                return redirect('teacher:create_session')
            
            selected_course = {
                'id': custom_course_code.lower().replace(' ', '_'),
                'code': custom_course_code,
                'name': custom_course_name,
                'student_count': 0
            }
        else:
            selected_course = next((c for c in courses if c['id'] == course_id), None)
            
            if not selected_course:
                messages.error(request, "Invalid course selected.")
                return redirect('teacher:create_session')

        # Generate unique session ID using current timestamp
        now = datetime.now()
        timestamp = int(now.timestamp())
        session_id = f"{course_id}_session_{timestamp}"
        
        # Create session data with actual current time
        new_session = {
            'id': session_id,
            'name': session_name,
            'course_name': selected_course['name'],
            'course_code': selected_course['code'],
            'students_present': 0,
            'total_students': selected_course['student_count'],
            'start_time': now.strftime('%I:%M %p'),
            'start_date': now.strftime('%B %d, %Y'),
            'duration': int(duration),
            'auto_end': auto_end,
            'status': 'active',
            'created_at': timestamp
        }
        
        # Store session in session storage
        active_sessions = request.session.get('active_sessions', [])
        active_sessions.append(new_session)
        request.session['active_sessions'] = active_sessions
        request.session.modified = True

        messages.success(
            request,
            f"✅ Session '{session_name}' created successfully for {selected_course['name']}."
        )
        messages.info(
            request,
            "📱 QR code generated. Students can now scan to mark attendance."
        )

        return redirect('teacher:teacher_dashboard')

    context = {
        'teacher_name': get_teacher_name(request),
        'courses': courses
    }

    return render(request, 'teacher/create_session.html', context)


def view_session(request, session_id):
    """View session details"""
    
    active_sessions = request.session.get('active_sessions', [])
    
    # Find the session
    session_data = None
    for session in active_sessions:
        if session.get('id') == session_id:
            session_data = session
            break
    
    # If session not found, use default data or show error
    if not session_data:
        messages.error(request, "Session not found.")
        return redirect('teacher:teacher_dashboard')
    
    # Calculate attendance rate
    students_present = session_data.get('students_present', 0)
    total_students = session_data.get('total_students', 1)
    attendance_rate = round((students_present / total_students) * 100, 1) if total_students > 0 else 0
    
    # Add calculated fields
    session_data['attendance_rate'] = attendance_rate

    # Demo attendance records (in a real app, these would come from database)
    attendance_records = [
        {'student_name': 'John Smith', 'student_id': 'ST001', 'time': '10:05 AM', 'method': 'fingerprint'},
        {'student_name': 'Emma Johnson', 'student_id': 'ST002', 'time': '10:07 AM', 'method': 'fingerprint'},
        {'student_name': 'Michael Brown', 'student_id': 'ST003', 'time': '10:10 AM', 'method': 'QR code'},
    ]

    context = {
        'session': session_data,
        'attendance_records': attendance_records,
        'teacher_name': get_teacher_name(request),
    }

    return render(request, 'teacher/view_session.html', context)


def end_session(request, session_id):
    """End an active session"""
    
    active_sessions = request.session.get('active_sessions', [])
    
    # Find and remove the session
    session_found = False
    updated_sessions = []
    ended_session = None
    
    for session in active_sessions:
        if session.get('id') == session_id:
            session_found = True
            ended_session = session
            # Don't add to updated_sessions (effectively removing it)
        else:
            updated_sessions.append(session)
    
    if session_found:
        # Update session storage
        request.session['active_sessions'] = updated_sessions
        request.session.modified = True
        
        messages.success(
            request,
            f"Session '{ended_session.get('name', 'Unknown')}' has been ended successfully."
        )
    else:
        messages.error(request, "Session not found or already ended.")
    
    return redirect('teacher:teacher_dashboard')


def attendance_reports(request):
    """View attendance reports"""

    context = {
        'teacher_name': get_teacher_name(request),
        'reports': [
            {'course': 'CS101', 'date': '2024-01-15', 'present': 35, 'absent': 5, 'rate': 87.5},
            {'course': 'CS201', 'date': '2024-01-15', 'present': 28, 'absent': 4, 'rate': 87.5},
            {'course': 'CS101', 'date': '2024-01-14', 'present': 38, 'absent': 2, 'rate': 95.0},
        ]
    }

    return render(request, 'teacher/reports.html', context)


def manage_students(request):
    """Manage students in courses"""

    context = {
        'teacher_name': get_teacher_name(request),
        'courses': [
            {
                'code': 'CS101',
                'name': 'Computer Science 101',
                'students': [
                    {'id': 'ST001', 'name': 'John Smith', 'email': 'john@example.com'},
                    {'id': 'ST002', 'name': 'Emma Johnson', 'email': 'emma@example.com'},
                    {'id': 'ST003', 'name': 'Michael Brown', 'email': 'michael@example.com'},
                ]
            },
            {
                'code': 'CS201',
                'name': 'Database Systems',
                'students': [
                    {'id': 'ST004', 'name': 'Sarah Davis', 'email': 'sarah@example.com'},
                    {'id': 'ST005', 'name': 'Robert Wilson', 'email': 'robert@example.com'},
                ]
            }
        ]
    }

    return render(request, 'teacher/manage_students.html', context)
