from django.shortcuts import render, redirect
from django.contrib import messages


# def admin_login(request):
#     """
#     Temporary admin login
#     Accepts ANY username & password
#     """
#     if request.method == 'POST':
#         username = request.POST.get('username')
#         password = request.POST.get('password')

#         if not username or not password:
#             messages.error(request, "Please enter username and password")
#             return redirect('system_admin:admin_login')

#         # TEMPORARY: accept any credentials
#         messages.success(request, f"Welcome {username}! Logged in successfully.")
#         return redirect('system_admin:admin_dashboard')

#     return render(request, 'system_admin/admin_login.html')


def admin_dashboard(request):
    """System admin dashboard (NO AUTH)"""
    return render(request, 'system_admin/dashboard.html')


def enroll_fingerprint(request):
    """Enroll student fingerprints (NO AUTH)"""
    return render(request, 'system_admin/enroll.html')
