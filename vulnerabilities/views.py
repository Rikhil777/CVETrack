from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from .utils import fetch_single_cve_from_nvd
from .models import Vulnerability



@login_required
def cve_list(request):

    # ── Smart auto-fetch ─────────────────────────────────────
    should_fetch = False

    try:
        from .models import FetchLog
        log = FetchLog.objects.filter(name='cve_fetch').first()

        if not log:
            should_fetch = True
        elif (timezone.now() - log.last_fetch) > timedelta(hours=6):
            should_fetch = True

    except Exception:
        should_fetch = False

    if should_fetch:
        from django.core.management import call_command
        call_command('fetch_cves')

    # ── CVE List + Search ────────────────────────────────────
    cves = Vulnerability.objects.all()
    temporary_cve = None

    query = request.GET.get('q', '').strip()

    if query:
        cves = cves.filter(
            Q(cve_id__icontains=query) |
            Q(description__icontains=query)
        )

        # If not found in local DB and user searched exact CVE ID,
        # fetch it temporarily from NVD.
        if not cves.exists() and query.upper().startswith('CVE-'):
            temporary_cve = fetch_single_cve_from_nvd(query.upper())

    severity = request.GET.get('severity', '')
    if severity:
        cves = cves.filter(severity=severity)

    total    = Vulnerability.objects.count()
    critical = Vulnerability.objects.filter(severity='CRITICAL').count()
    high     = Vulnerability.objects.filter(severity='HIGH').count()
    medium   = Vulnerability.objects.filter(severity='MEDIUM').count()
    low      = Vulnerability.objects.filter(severity='LOW').count()

    return render(request, 'vulnerabilities/cve_list.html', {
        'cves':          cves,
        'temporary_cve': temporary_cve,
        'query':         query,
        'severity':      severity,
        'total':         total,
        'critical':      critical,
        'high':          high,
        'medium':        medium,
        'low':           low,
    })

# ── CVE Detail ─────────────────────────────────────────────────────────
@login_required
def cve_detail(request, cve_id):
    cve = get_object_or_404(Vulnerability, cve_id=cve_id)

    from users.models import WatchlistEntry
    watchlist_entry = WatchlistEntry.objects.filter(
        user=request.user,
        vulnerability=cve
    ).first()

    return render(request, 'vulnerabilities/cve_detail.html', {
        'cve':             cve,
        'watchlist_entry': watchlist_entry,
    })


# ── Charts ─────────────────────────────────────────────────────────────
@login_required
def charts_view(request):
    from django.db.models import Count
    from django.db.models.functions import TruncMonth
    import json

    # Chart 1 — severity counts
    severity_data = (
        Vulnerability.objects
        .values('severity')
        .annotate(count=Count('id'))
        .order_by('severity')
    )

    severity_labels = []
    severity_counts = []
    for item in severity_data:
        severity_labels.append(item['severity'])
        severity_counts.append(item['count'])

    # Chart 2 — top 10 CVSS scores
    top_cves = (
        Vulnerability.objects
        .exclude(cvss_score__isnull=True)
        .order_by('-cvss_score')[:10]
    )

    top_labels     = [cve.cve_id for cve in top_cves]
    top_scores     = [cve.cvss_score for cve in top_cves]
    top_severities = [cve.severity for cve in top_cves]

    # Chart 3 — CVEs per month
    monthly_data = (
        Vulnerability.objects
        .exclude(published_date__isnull=True)
        .annotate(month=TruncMonth('published_date'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )

    monthly_labels = []
    monthly_counts = []
    for item in monthly_data:
        monthly_labels.append(item['month'].strftime('%b %Y'))
        monthly_counts.append(item['count'])

    # Summary numbers
    total    = Vulnerability.objects.count()
    critical = Vulnerability.objects.filter(severity='CRITICAL').count()
    high     = Vulnerability.objects.filter(severity='HIGH').count()
    medium   = Vulnerability.objects.filter(severity='MEDIUM').count()
    low      = Vulnerability.objects.filter(severity='LOW').count()

    return render(request, 'vulnerabilities/charts.html', {
        'severity_labels': json.dumps(severity_labels),
        'severity_counts': json.dumps(severity_counts),
        'top_labels':      json.dumps(top_labels),
        'top_scores':      json.dumps(top_scores),
        'top_severities':  json.dumps(top_severities),
        'monthly_labels':  json.dumps(monthly_labels),
        'monthly_counts':  json.dumps(monthly_counts),
        'total':    total,
        'critical': critical,
        'high':     high,
        'medium':   medium,
        'low':      low,
    })