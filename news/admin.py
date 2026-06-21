from django.contrib import admin
from django.utils.html import format_html
from .models import NewsArticle, NewsFetchLog


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):

    list_display = (
        'title_display',
        'source_badge',
        'published_date',
        'url_link',
    )

    list_filter = ('source', 'published_date')
    search_fields = ('title', 'summary', 'source')
    ordering = ('-published_date',)
    list_per_page = 25
    readonly_fields = ('url', 'fetched_at', 'url_link')

    fieldsets = (
        ('Article', {
            'fields': ('title', 'source', 'url', 'url_link'),
        }),
        ('Content', {
            'fields': ('summary',),
        }),
        ('Dates', {
            'fields': ('published_date', 'fetched_at'),
            'classes': ('collapse',),
        }),
    )

    def title_display(self, obj):
        title = obj.title[:80] + '...' if len(obj.title) > 80 else obj.title

        return format_html(
            '<span style="font-weight:600;color:#1e40af">{}</span>',
            title
        )

    title_display.short_description = 'Title'
    title_display.admin_order_field = 'title'

    def source_badge(self, obj):
        colors = {
            'The Hacker News': '#1d4ed8',
            'BleepingComputer': '#dc2626',
            'Dark Reading': '#16a34a',
            'Threatpost': '#7c3aed',
            'CISA Advisories': '#d97706',
        }

        bg = colors.get(obj.source, '#6b7280')

        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;'
            'border-radius:20px;font-size:11px;font-weight:700">{}</span>',
            bg,
            obj.source
        )

    source_badge.short_description = 'Source'
    source_badge.admin_order_field = 'source'

    def url_link(self, obj):
        return format_html(
            '<a href="{}" target="_blank" style="color:#3b82f6">{} </a>',
            obj.url,
            'Open Article ↗'
        )

    url_link.short_description = 'Link'


@admin.register(NewsFetchLog)
class NewsFetchLogAdmin(admin.ModelAdmin):
    list_display = ('name', 'last_fetch_display', 'status')
    readonly_fields = ('name', 'last_fetch')

    def last_fetch_display(self, obj):
        if not obj.last_fetch:
            return format_html(
                '<span style="color:#ef4444">{}</span>',
                'Never fetched'
            )

        return format_html(
            '<span style="color:#10b981">{}</span>',
            obj.last_fetch.strftime('%b %d, %Y at %H:%M UTC')
        )

    last_fetch_display.short_description = 'Last Fetch'

    def status(self, obj):
        if not obj.last_fetch:
            return format_html(
                '<span style="background:#dc2626;color:#fff;padding:2px 10px;'
                'border-radius:20px;font-size:11px;font-weight:700">{}</span>',
                'NEVER RAN'
            )

        from django.utils import timezone
        from datetime import timedelta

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