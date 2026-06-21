import requests
from django.core.management.base import BaseCommand
from vulnerabilities.models import Vulnerability
from datetime import datetime, timedelta
from vulnerabilities.models import FetchLog


class Command(BaseCommand):
    # This text shows when you run: python manage.py help fetch_cves
    help = 'Fetch recent CVEs from the NVD API and save them to the database'

    def handle(self, *args, **options):
        self.stdout.write('Starting CVE fetch from NVD API...')

        url = 'https://services.nvd.nist.gov/rest/json/cves/2.0/'

        # Fetch CVEs published in the last 90 days
        end_date   = datetime.utcnow()
        start_date = end_date - timedelta(days=90)
        
        params = {
            'resultsPerPage': 100,   # fetch 50 CVEs at a time (max is 2000)
            'startIndex': 0,        # start from the beginning
            'pubStartDate': start_date.strftime('%Y-%m-%dT%H:%M:%S.000'),
            'pubEndDate':   end_date.strftime('%Y-%m-%dT%H:%M:%S.000'),
        }

        # ── Make the API request ──────────────────────────────────────
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()   # raises error if status is 4xx/5xx
        except requests.exceptions.Timeout:
            self.stderr.write('Error: Request timed out. Try again.')
            return
        except requests.exceptions.RequestException as e:
            self.stderr.write(f'Error connecting to NVD API: {e}')
            return

        data = response.json()

        # ── Check the response structure ──────────────────────────────
        vulnerabilities = data.get('vulnerabilities', [])
        self.stdout.write(f'Received {len(vulnerabilities)} CVEs from API.')

        # ── Loop through each CVE and save to database ────────────────
        created_count = 0
        updated_count = 0

        for item in vulnerabilities:
            cve_data = item.get('cve', {})

            # --- CVE ID (e.g. CVE-2024-1234) ---
            cve_id = cve_data.get('id', '')
            if not cve_id:
                continue   # skip if no ID

            # --- Description (we want English) ---
            descriptions = cve_data.get('descriptions', [])
            description = 'No description available.'
            for d in descriptions:
                if d.get('lang') == 'en':
                    description = d.get('value', description)
                    break

            # --- CVSS Score and Severity ---
            # NVD provides CVSSv3.1, v3.0, or v2 — we try in that order
            cvss_score = None
            severity = 'NONE'
            metrics = cve_data.get('metrics', {})

            for metric_key in ['cvssMetricV31', 'cvssMetricV30', 'cvssMetricV2']:
                metric_list = metrics.get(metric_key, [])
                if metric_list:
                    cvss_data = metric_list[0].get('cvssData', {})
                    cvss_score = cvss_data.get('baseScore')
                    
                    severity = cvss_data.get('baseSeverity', '')

                    if not severity:
                        severity = metric_list[0].get('baseSeverity', 'NONE')

                    severity = severity.upper()
                    break

            # --- Published & Modified Dates ---
            published_date = cve_data.get('published')    # string like "2024-01-15T10:00:00.000"
            modified_date  = cve_data.get('lastModified')

            # --- References (links to patches, advisories, etc.) ---
            refs = []
            for ref in cve_data.get('references', [])[:5]:   # max 5 refs
                refs.append(ref.get('url', ''))

            # --- Save to database ---
            # update_or_create: updates if cve_id exists, creates if not
            obj, was_created = Vulnerability.objects.update_or_create(
                cve_id=cve_id,
                defaults={
                    'description':    description,
                    'severity':       severity,
                    'cvss_score':     cvss_score,
                    'published_date': published_date,
                    'references':     refs,
                }
            )

            if was_created:
                created_count += 1
            else:
                updated_count += 1
        
        
        
                # ── Delete old CVEs not in watchlist ──────────────────────────
        try:
            from django.utils import timezone
            from users.models import WatchlistEntry

            cutoff_date = timezone.now() - timedelta(days=90)

            watchlisted_vulnerability_ids = WatchlistEntry.objects.values_list(
                'vulnerability_id',
                flat=True
            )

            deleted_count, _ = Vulnerability.objects.filter(
                published_date__lt=cutoff_date
            ).exclude(
                id__in=watchlisted_vulnerability_ids
            ).delete()

            self.stdout.write(
                f'Deleted {deleted_count} old CVEs not present in watchlist.'
            )

        except Exception as e:
            self.stderr.write(f'Cleanup skipped: {e}')
            
            
        # Save the fetch time so the view knows when we last ran

        FetchLog.objects.update_or_create(
            name='cve_fetch',
            defaults={'last_fetch': datetime.utcnow()}
        )

        # ── Done ──────────────────────────────────────────────────────
        self.stdout.write(self.style.SUCCESS(
            f'Done! Created: {created_count} new | Updated: {updated_count} existing'
        ))