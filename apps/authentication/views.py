"""
Authentication views for Firebase
"""
from django.shortcuts import render, redirect
from django.contrib import messages

def landing_page(request):
    """Landing page with role selection"""
    return render(request, 'authentication/landing.html')

def login_student(request):
    """Student login"""
    print(f"📝 Student login accessed via: {request.path}")
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        
        # For demo purposes
        if email == 'student@example.com' and password == 'student123':
            messages.success(request, "Student login successful!")
            
            # Create session data
            request.session['user_role'] = 'student'
            request.session['user_email'] = email
            request.session['user_name'] = 'Student Demo'
            
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid credentials. Try: student@example.com / student123")
    
    context = {
        'page_title': 'Student Login',
        'form_action': 'login_student'
    }
    return render(request, 'authentication/login_student.html', context)

def login_teacher(request):
    """Teacher login"""
    print(f"📝 Teacher login accessed via: {request.path}")
    print(f"📝 Rendering template: authentication/login_teacher.html")
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        
        # For demo purposes
        if email == 'professor@example.edu' and password == 'teacher123':
            messages.success(request, "Teacher login successful!")
            
            # Create session data
            request.session['user_role'] = 'teacher'
            request.session['user_email'] = email
            request.session['user_name'] = 'Professor Demo'
            
            return redirect('teacher:teacher_dashboard')
        else:
            messages.error(request, "Invalid credentials. Try: professor@example.edu / teacher123")
    
    context = {
        'page_title': 'Teacher Login',
        'form_action': 'login_teacher'
    }
    return render(request, 'authentication/login_teacher.html', context)

def login_admin(request):
    """Admin login (TEMP: accept any credentials)"""
    print(f"📝 Admin login accessed via: {request.path}")

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        if not username or not password:
            messages.error(request, "Please enter username and password")
            return redirect('login_admin')

        # TEMP: accept ANY credentials
        request.session['user_role'] = 'admin'
        request.session['user_name'] = username

        messages.success(request, f"Welcome {username}! Logged in successfully.")
        return redirect('system_admin:admin_dashboard')

    return render(request, 'authentication/login_admin.html')


def logout_view(request):
    """Logout all users"""
    request.session.flush()
    messages.success(request, "You have been logged out successfully.")
    return redirect('landing_page')