from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages


# ── Register ──────────────────────────────────────────────────────────
def register_view(request):
    # If user is already logged in, send them to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username   = request.POST.get('username', '').strip()
        email      = request.POST.get('email', '').strip()
        password1  = request.POST.get('password1', '')
        password2  = request.POST.get('password2', '')

        # ── Validation ──────────────────────────────
        error = None

        if not username:
            error = 'Username is required.'
        elif len(username) < 3:
            error = 'Username must be at least 3 characters.'
        elif User.objects.filter(username=username).exists():
            error = 'That username is already taken.'
        elif not email:
            error = 'Email is required.'
        elif not password1:
            error = 'Password is required.'
        elif len(password1) < 6:
            error = 'Password must be at least 6 characters.'
        elif password1 != password2:
            error = 'Passwords do not match.'

        if error:
            return render(request, 'users/register.html', {
                'error':    error,
                'username': username,
                'email':    email,
            })

        # ── Create the user ──────────────────────────
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        # Log them in immediately after registering
        login(request, user)
        messages.success(request, f'Welcome, {username}! Your account has been created.')
        return redirect('dashboard')

    # GET request — just show the empty form
    return render(request, 'users/register.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            return render(request, 'users/login.html', {
                'error':    'Please enter both username and password.',
                'username': username,
            })

        user = authenticate(request, username=username, password=password)

        if user is not None:

            # ── Block admin/staff accounts from website login ──
            if user.is_staff or user.is_superuser:
                return render(request, 'users/login.html', {
                    'error':    'Admin accounts cannot log into the website. Use /admin/ instead.',
                    'username': username,
                })

            login(request, user)
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)

        else:
            return render(request, 'users/login.html', {
                'error':    'Incorrect username or password.',
                'username': username,
            })

    return render(request, 'users/login.html')

# ── Logout ─────────────────────────────────────────────────────────────
def logout_view(request):
    # Only log out on POST request (security best practice)
    if request.method == 'POST':
        logout(request)
        return redirect('home')
    return redirect('home')


# ── Dashboard ──────────────────────────────────────────────────────────
@login_required   # redirects to login page if not logged in
def dashboard_view(request):
    from vulnerabilities.models import Vulnerability
    from django.db.models import Count

    # Stats for the dashboard
    total_cves    = Vulnerability.objects.count()
    critical_cves = Vulnerability.objects.filter(severity='CRITICAL').count()
    high_cves     = Vulnerability.objects.filter(severity='HIGH').count()

    # Latest 5 critical CVEs
    recent_critical = Vulnerability.objects.filter(
        severity='CRITICAL'
    ).order_by('-published_date')[:5]

    return render(request, 'users/dashboard.html', {
        'total_cves':     total_cves,
        'critical_cves':  critical_cves,
        'high_cves':      high_cves,
        'recent_critical': recent_critical,
    })
    
    

from .models import UserProfile, WatchlistEntry   # ← update this import at the top


# ── Watchlist Page ─────────────────────────────────────────────────────
@login_required
def watchlist_view(request):
    # Get all watchlist entries for the logged in user
    # select_related fetches the vulnerability data in the same DB query
    # instead of making a separate query for each entry (more efficient)
    entries = WatchlistEntry.objects.filter(
        user=request.user
    ).select_related('vulnerability')

    return render(request, 'users/watchlist.html', {
        'entries': entries,
    })


# ── Add to Watchlist ────────────────────────────────────────────────────
@login_required
def watchlist_add(request, cve_id):
    if request.method == 'POST':
        from vulnerabilities.models import Vulnerability
        from django.shortcuts import get_object_or_404

        cve   = get_object_or_404(Vulnerability, cve_id=cve_id)
        notes = request.POST.get('notes', '').strip()

        # get_or_create returns (object, created)
        # created is True if it was just made, False if it already existed
        entry, created = WatchlistEntry.objects.get_or_create(
            user=request.user,
            vulnerability=cve,
            defaults={'notes': notes}
        )

        if not created:
            # Already in watchlist — update the note if they wrote one
            if notes:
                entry.notes = notes
                entry.save()

    # Always go back to the CVE detail page after adding
    return redirect('cve_detail', cve_id=cve_id)


# ── Remove from Watchlist ───────────────────────────────────────────────
@login_required
def watchlist_remove(request, pk):
    if request.method == 'POST':
        # Make sure the entry belongs to the logged in user
        # A user should never be able to delete someone else's entry
        entry = WatchlistEntry.objects.filter(
            pk=pk,
            user=request.user
        ).first()

        if entry:
            entry.delete()

    return redirect('watchlist')


from django.contrib.auth import update_session_auth_hash


@login_required
def edit_profile(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name  = request.POST.get('last_name', '').strip()
        email      = request.POST.get('email', '').strip()

        user = request.user
        user.first_name = first_name
        user.last_name  = last_name
        user.email      = email
        user.save()

        # Handle avatar upload
        if request.FILES.get('avatar'):
            profile = user.profile
            # Delete old avatar if exists
            if profile.avatar:
                profile.avatar.delete(save=False)
            profile.avatar = request.FILES['avatar']
            profile.save()

        return render(request, 'users/edit_profile.html', {
            'success': 'Profile updated successfully!'
        })

    return render(request, 'users/edit_profile.html')


@login_required
def change_password(request):
    if request.method == 'POST':
        current_password = request.POST.get('current_password', '')
        new_password1    = request.POST.get('new_password1', '')
        new_password2    = request.POST.get('new_password2', '')

        error   = None
        success = None

        if not request.user.check_password(current_password):
            error = 'Current password is incorrect.'
        elif len(new_password1) < 6:
            error = 'New password must be at least 6 characters.'
        elif new_password1 != new_password2:
            error = 'New passwords do not match.'
        else:
            request.user.set_password(new_password1)
            request.user.save()
            # Keep user logged in after password change
            update_session_auth_hash(request, request.user)
            success = 'Password changed successfully!'

        return render(request, 'users/change_password.html', {
            'error': error, 'success': success
        })

    return render(request, 'users/change_password.html')


@login_required
def watchlist_add_temp(request):
    if request.method == 'POST':
        cve_id = request.POST.get('cve_id', '').strip().upper()

        if cve_id:
            from vulnerabilities.utils import fetch_single_cve_from_nvd, save_cve_to_database

            cve_dict = fetch_single_cve_from_nvd(cve_id)

            if cve_dict:
                vulnerability = save_cve_to_database(cve_dict)

                if vulnerability:
                    WatchlistEntry.objects.get_or_create(
                        user=request.user,
                        vulnerability=vulnerability
                    )

    return redirect('watchlist')