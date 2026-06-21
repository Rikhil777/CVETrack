from django.shortcuts import render, redirect


def home(request):
    # If already logged in send to CVE list
    if request.user.is_authenticated:
        return redirect('users/dashboard')
    return render(request, 'landing.html')

