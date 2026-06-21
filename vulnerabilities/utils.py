import requests
from vulnerabilities.models import Vulnerability


def fetch_single_cve_from_nvd(cve_id):
    """
    Fetch one CVE from NVD temporarily.
    This DOES NOT save the CVE into database.
    It only returns a Python dictionary.
    """

    url = 'https://services.nvd.nist.gov/rest/json/cves/2.0/'

    params = {
        'cveId': cve_id.upper()
    }

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
    except requests.exceptions.RequestException:
        return None

    data = response.json()
    vulnerabilities = data.get('vulnerabilities', [])

    if not vulnerabilities:
        return None

    cve_data = vulnerabilities[0].get('cve', {})

    fetched_cve_id = cve_data.get('id', '')
    if not fetched_cve_id:
        return None

    description = 'No description available.'
    for d in cve_data.get('descriptions', []):
        if d.get('lang') == 'en':
            description = d.get('value', description)
            break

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

    refs = []
    for ref in cve_data.get('references', [])[:5]:
        refs.append(ref.get('url', ''))

    return {
        'cve_id': fetched_cve_id,
        'description': description,
        'severity': severity,
        'cvss_score': cvss_score,
        'published_date': cve_data.get('published'),
        'modified_date': cve_data.get('lastModified'),
        'references': refs,
        'is_temporary': True,
    }


def save_cve_to_database(cve_dict):
    """
    Save CVE only when user adds it to watchlist.
    """

    if not cve_dict:
        return None

    vulnerability, created = Vulnerability.objects.update_or_create(
        cve_id=cve_dict['cve_id'],
        defaults={
            'description': cve_dict.get('description'),
            'severity': cve_dict.get('severity', 'NONE'),
            'cvss_score': cve_dict.get('cvss_score'),
            'published_date': cve_dict.get('published_date'),
            'modified_date': cve_dict.get('modified_date'),
            'references': cve_dict.get('references', []),
        }
    )

    return vulnerability