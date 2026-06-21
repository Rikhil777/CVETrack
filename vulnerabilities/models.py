from django.db import models

# Create your models here.

from django.db import models

class Vulnerability(models.Model):
    SEVERITY_CHOICES = [
        ('CRITICAL', 'Critical'),
        ('HIGH', 'High'),
        ('MEDIUM', 'Medium'),
        ('LOW', 'Low'),
        ('NONE', 'None'),
    ]

    cve_id        = models.CharField(max_length=20, unique=True)
    description   = models.TextField()
    severity      = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default='NONE')
    cvss_score    = models.FloatField(null=True, blank=True)
    published_date = models.DateTimeField(null=True, blank=True)
    modified_date   = models.DateTimeField(null=True, blank=True)
    references    = models.JSONField(default=list)
    created_at    = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-published_date']

    def __str__(self):
        return self.cve_id
    


class FetchLog(models.Model):
    name       = models.CharField(max_length=50, unique=True)
    last_fetch = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.name} — {self.last_fetch}'
