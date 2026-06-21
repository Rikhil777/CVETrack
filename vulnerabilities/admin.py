from django.contrib import admin
from django.utils.html import format_html
from .models import Vulnerability, FetchLog


@admin.register(Vulnerability)
class VulnerabilityAdmin(admin.ModelAdmin):

    list_display = (
        'cve_id_display',
        'severity_badge',
        'cvss_score_display',
        'published_date',
        'short_description',
    )

    list_filter = ('severity', 'published_date')
    search_fields = ('cve_id', 'description')
    ordering = ('-published_date',)
    list_per_page = 25

    readonly_fields = ('cve_id', 'created_at')

    fieldsets = (
        ('CVE Identification', {
            'fields': ('cve_id', 'severity', 'cvss_score'),
        }),
        ('Details', {
            'fields': ('description', 'references'),
        }),
        ('Dates', {
            'fields': ('published_date', 'modified_date', 'created_at'),
            'classes': ('collapse',),
        }),
    )

    def cve_id_display(self, obj):
        cve_id = obj.cve_id or '-'

        return format_html(
            '<span style="font-family:monospace;font-weight:700;color:#3b82f6">{}</span>',
            cve_id
        )

    cve_id_display.short_description = 'CVE ID'
    cve_id_display.admin_order_field = 'cve_id'

    def severity_badge(self, obj):
        severity = obj.severity or 'NONE'

        colors = {
            'CRITICAL': '#dc2626',
            'HIGH': '#ea580c',
            'MEDIUM': '#d97706',
            'LOW': '#16a34a',
            'NONE': '#6b7280',
        }

        bg = colors.get(severity, '#6b7280')

        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;'
            'border-radius:20px;font-size:11px;font-weight:700">{}</span>',
            bg,
            severity
        )

    severity_badge.short_description = 'Severity'
    severity_badge.admin_order_field = 'severity'

    def cvss_score_display(self, obj):
        if obj.cvss_score is None:
            return format_html(
                '<span style="color:#6b7280">{}</span>',
                'N/A'
            )

        score = float(obj.cvss_score)

        if score >= 9.0:
            color = '#dc2626'
        elif score >= 7.0:
            color = '#ea580c'
        elif score >= 4.0:
            color = '#d97706'
        else:
            color = '#16a34a'

        return format_html(
            '<strong style="color:{};font-size:14px">{}</strong>',
            color,
            score
        )

    cvss_score_display.short_description = 'CVSS'
    cvss_score_display.admin_order_field = 'cvss_score'

    def short_description(self, obj):
        desc = obj.description or ''

        if not desc:
            return '-'

        text = desc[:100]

        if len(desc) > 100:
            text += '...'

        return format_html(
            '<span style="color:#6b7280;font-size:12px">{}</span>',
            text
        )

    short_description.short_description = 'Description'

    actions = ['mark_as_critical', 'export_cve_ids']

    def mark_as_critical(self, request, queryset):
        count = queryset.update(severity='CRITICAL')
        self.message_user(request, f'{count} CVEs marked as CRITICAL.')

    mark_as_critical.short_description = 'Mark selected as CRITICAL'

    def export_cve_ids(self, request, queryset):
        ids = ', '.join(queryset.values_list('cve_id', flat=True))
        self.message_user(request, f'CVE IDs: {ids}')

    export_cve_ids.short_description = 'Show CVE IDs of selected'


@admin.register(FetchLog)
class FetchLogAdmin(admin.ModelAdmin):
    list_display = ('name', 'last_fetch_display', 'status')
    readonly_fields = ('name', 'last_fetch')

    def last_fetch_display(self, obj):
        if not obj.last_fetch:
            return format_html(
                '<span style="color:#ef4444">{}</span>',
                'Never fetched'
            )

        formatted = obj.last_fetch.strftime('%b %d, %Y at %H:%M UTC')

        return format_html(
            '<span style="color:#10b981">{}</span>',
            formatted
        )

    last_fetch_display.short_description = 'Last Fetch'

    def status(self, obj):
        from django.utils import timezone
        from datetime import timedelta

        if not obj.last_fetch:
            return format_html(
                '<span style="background:#dc2626;color:#fff;padding:2px 10px;'
                'border-radius:20px;font-size:11px;font-weight:700">{}</span>',
                'NEVER RAN'
            )

        age = timezone.now() - obj.last_fetch

        if age < timedelta(hours=6):
            return format_html(
                '<span style="background:#16a34a;color:#fff;padding:2px 10px;'
                'border-radius:20px;font-size:11px;font-weight:700">{}</span>',
                'FRESH'
            )

        return format_html(
            '<span style="background:#d97706;color:#fff;padding:2px 10px;'
            'border-radius:20px;font-size:11px;font-weight:700">{}</span>',
            'STALE'
        )

    status.short_description = 'Status'