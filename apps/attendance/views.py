from django.shortcuts import render

def scan_fingerprint(request):
    return render(request, 'attendance/scan.html')