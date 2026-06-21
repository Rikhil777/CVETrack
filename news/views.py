from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from .models import NewsArticle


@login_required
def news_dashboard(request):

    # ── Smart auto-fetch ─────────────────────────────────────
    should_fetch = False

    try:
        from news.models import NewsFetchLog
        log = NewsFetchLog.objects.filter(name='news_fetch').first()

        if not log:
            should_fetch = True
        elif (timezone.now() - log.last_fetch) > timedelta(hours=6):
            should_fetch = True

    except Exception:
        should_fetch = False

    if should_fetch:
        from django.core.management import call_command
        call_command('fetch_news')

    # ── Rest of view ─────────────────────────────────────────
    articles = NewsArticle.objects.all()

    source = request.GET.get('source', '')
    if source:
        articles = articles.filter(source=source)

    query = request.GET.get('q', '')
    if query:
        from django.db.models import Q
        articles = articles.filter(
            Q(title__icontains=query) |
            Q(summary__icontains=query) |
            Q(source__icontains=query)
        )

    all_sources = NewsArticle.objects.values_list(
        'source', flat=True
    ).distinct()

    return render(request, 'news/dashboard.html', {
        'articles':    articles[:60],
        'source':      source,
        'query':       query,
        'all_sources': all_sources,
        'total':       NewsArticle.objects.count(),
    })