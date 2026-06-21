from django.db import models

# Create your models here.


class NewsArticle(models.Model):
    title          = models.CharField(max_length=500)
    url            = models.URLField(unique=True)   # unique stops duplicates
    source         = models.CharField(max_length=100)
    summary        = models.TextField(blank=True)
    published_date = models.DateTimeField(null=True, blank=True)
    fetched_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-published_date']

    def __str__(self):
        return f'[{self.source}] {self.title}'
    

class NewsFetchLog(models.Model):
    name       = models.CharField(max_length=50, unique=True)
    last_fetch = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.name} — {self.last_fetch}'