from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import UserProfile, WatchlistEntry


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fields = ('avatar', 'email_alerts')
    readonly_fields = ()


class WatchlistInline(admin.TabularInline):
    model = WatchlistEntry
    extra = 0
    readonly_fields = ('vulnerability', 'added_at')
    fields = ('vulnerability', 'notes', 'added_at')
    verbose_name_plural = 'Watchlist Entries'


class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline, WatchlistInline)

    list_display = (
        'username_display',
        'email',
        'full_name',
        'is_staff_badge',
        'is_active_badge',
        'date_joined',
        'watchlist_count',
    )

    list_filter = ('is_staff', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    list_per_page = 20

    def username_display(self, obj):
        return format_html(
            '<strong style="color:#1d4ed8">{}</strong>',
            obj.username
        )

    username_display.short_description = 'Username'
    username_display.admin_order_field = 'username'

    def full_name(self, obj):
        name = f'{obj.first_name} {obj.last_name}'.strip()

        if name:
            return format_html(
                '<span style="color:#374151">{}</span>',
                name
            )

        return format_html(
            '<span style="color:#9ca3af">{}</span>',
            '—'
        )

    full_name.short_description = 'Name'

    def is_staff_badge(self, obj):
        if obj.is_staff:
            return format_html(
                '<span style="background:#7c3aed;color:#fff;padding:2px 10px;'
                'border-radius:20px;font-size:11px;font-weight:700">{}</span>',
                'ADMIN'
            )

        return format_html(
            '<span style="background:#374151;color:#9ca3af;padding:2px 10px;'
            'border-radius:20px;font-size:11px;">{}</span>',
            'USER'
        )

    is_staff_badge.short_description = 'Role'

    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="background:#16a34a;color:#fff;padding:2px 10px;'
                'border-radius:20px;font-size:11px;font-weight:700">{}</span>',
                'ACTIVE'
            )

        return format_html(
            '<span style="background:#dc2626;color:#fff;padding:2px 10px;'
            'border-radius:20px;font-size:11px;font-weight:700">{}</span>',
            'INACTIVE'
        )

    is_active_badge.short_description = 'Status'

    def watchlist_count(self, obj):
        count = obj.watchlist.count()

        if count == 0:
            return format_html(
                '<span style="color:#9ca3af">{}</span>',
                0
            )

        return format_html(
            '<span style="background:#1d4ed8;color:#fff;padding:2px 9px;'
            'border-radius:20px;font-size:12px;font-weight:700">{}</span>',
            count
        )

    watchlist_count.short_description = 'Watchlist'

    actions = ['activate_users', 'deactivate_users']

    def activate_users(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} users activated.')

    activate_users.short_description = 'Activate selected users'

    def deactivate_users(self, request, queryset):
        count = queryset.filter(is_superuser=False).update(is_active=False)
        self.message_user(request, f'{count} users deactivated.')

    deactivate_users.short_description = 'Deactivate selected users'


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


@admin.register(WatchlistEntry)
class WatchlistEntryAdmin(admin.ModelAdmin):
    list_display = (
        'user_display',
        'cve_display',
        'severity_display',
        'notes_preview',
        'added_at',
    )

    list_filter = ('added_at', 'vulnerability__severity')
    search_fields = ('user__username', 'vulnerability__cve_id', 'notes')
    ordering = ('-added_at',)
    list_per_page = 25
    readonly_fields = ('user', 'vulnerability', 'added_at')

    def user_display(self, obj):
        return format_html(
            '<strong style="color:#1d4ed8">{}</strong>',
            obj.user.username
        )

    user_display.short_description = 'User'

    def cve_display(self, obj):
        return format_html(
            '<span style="font-family:monospace;font-weight:700;color:#3b82f6">{}</span>',
            obj.vulnerability.cve_id
        )

    cve_display.short_description = 'CVE ID'

    def severity_display(self, obj):
        colors = {
            'CRITICAL': '#dc2626',
            'HIGH': '#ea580c',
            'MEDIUM': '#d97706',
            'LOW': '#16a34a',
            'NONE': '#6b7280',
        }

        severity = obj.vulnerability.severity or 'NONE'
        color = colors.get(severity, '#6b7280')

        return format_html(
            '<span style="background:{};color:#fff;padding:2px 9px;'
            'border-radius:20px;font-size:11px;font-weight:700">{}</span>',
            color,
            severity
        )

    severity_display.short_description = 'Severity'

    def notes_preview(self, obj):
        if obj.notes:
            note = obj.notes[:60] + '...' if len(obj.notes) > 60 else obj.notes

            return format_html(
                '<span style="color:#6b7280;font-size:12px">{}</span>',
                note
            )

        return format_html(
            '<span style="color:#d1d5db;font-style:italic">{}</span>',
            'No note'
        )

    notes_preview.short_description = 'Notes'