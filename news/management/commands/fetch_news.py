import feedparser
from django.core.management.base import BaseCommand
from dateutil.parser import parse as parse_date
from news.models import NewsArticle


# These are the RSS feeds we will pull from
# All are free, public, security-focused sources
RSS_FEEDS = [
    {
        'url':    'https://feeds.feedburner.com/TheHackersNews',
        'source': 'The Hacker News',
    },
    {
        'url':    'https://www.bleepingcomputer.com/feed/',
        'source': 'BleepingComputer',
    },
    {
        'url':    'https://www.darkreading.com/rss.xml',
        'source': 'Dark Reading',
    },
    {
        'url':    'https://threatpost.com/feed/',
        'source': 'Threatpost',
    },
    {
        'url':    'https://www.cisa.gov/cybersecurity-advisories/all.xml',
        'source': 'CISA Advisories',
    },
]


class Command(BaseCommand):
    help = 'Fetch latest security news from RSS feeds'

    def handle(self, *args, **options):
        self.stdout.write('Fetching security news from RSS feeds...')

        total_created = 0
        total_skipped = 0

        for feed_info in RSS_FEEDS:
            feed_url    = feed_info['url']
            source_name = feed_info['source']

            self.stdout.write(f'  → Fetching from {source_name}...')

            try:
                # feedparser.parse() reads and parses the RSS feed
                feed = feedparser.parse(feed_url)
            except Exception as e:
                self.stderr.write(f'    Error reading {source_name}: {e}')
                continue

            # each feed has a list of entries (articles)
            for entry in feed.entries[:15]:   # max 15 articles per source

                # --- URL (required, must be unique) ---
                url = entry.get('link', '').strip()
                if not url:
                    continue

                # --- Title ---
                title = entry.get('title', 'No title')[:500]

                # --- Summary / Description ---
                # RSS feeds use different field names for the body text
                summary = ''
                if entry.get('summary'):
                    summary = entry.summary
                elif entry.get('description'):
                    summary = entry.description

                # Clean up HTML tags from summary if present
                # Simple approach — remove anything between < and >
                import re
                summary = re.sub(r'<[^>]+>', '', summary).strip()
                summary = summary[:1000]   # cap at 1000 chars

                # --- Published Date ---
                published = None
                date_str = entry.get('published', '') or entry.get('updated', '')
                if date_str:
                    try:
                        published = parse_date(date_str)
                    except Exception:
                        published = None

                # --- Save to database ---
                # get_or_create uses URL as the unique key
                article, created = NewsArticle.objects.get_or_create(
                    url=url,
                    defaults={
                        'title':          title,
                        'source':         source_name,
                        'summary':        summary,
                        'published_date': published,
                    }
                )

                if created:
                    total_created += 1
                else:
                    total_skipped += 1

        self.stdout.write(self.style.SUCCESS(
            f'Done! Saved: {total_created} new articles | Skipped: {total_skipped} duplicates'
        ))
        
        from news.models import NewsFetchLog
        from datetime import datetime
        NewsFetchLog.objects.update_or_create(
            name='news_fetch',
            defaults={'last_fetch': datetime.utcnow()}
        )
        