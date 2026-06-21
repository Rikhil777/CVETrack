from django.db import models
from django.contrib.auth.models import User
from vulnerabilities.models import Vulnerability


class UserProfile(models.Model):
    # OneToOneField means one profile per user, always
    user           = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    email_alerts   = models.BooleanField(default=True) # receive alert emails or not
    avatar        = models.ImageField(upload_to='avatars/', null=True, blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} — Profile'
    
class WatchlistEntry(models.Model):
    user          = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watchlist')
    vulnerability = models.ForeignKey(Vulnerability, on_delete=models.CASCADE)
    notes         = models.TextField(blank=True)     # optional personal note
    added_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        # one user cannot watch the same CVE twice
        unique_together = ('user', 'vulnerability')
        ordering = ['-added_at']

    def __str__(self):
        return f'{self.user.username} → {self.vulnerability.cve_id}'