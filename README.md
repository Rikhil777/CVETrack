# CVETrack

CVETrack is a Django-based vulnerability intelligence and monitoring platform that fetches CVE data from the National Vulnerability Database and cybersecurity news from RSS feeds.

## Features

- Fetches recent CVEs from NVD API
- Stores and updates vulnerability records
- Search and filter CVEs by ID, description, and severity
- CVE detail pages
- User authentication
- User watchlist
- Cybersecurity news aggregation using RSS feeds
- Django REST Framework API endpoints
- Dark and light mode UI
- Custom Django admin panel

## Tech Stack

- Django
- Django REST Framework
- SQLite
- HTML, CSS, JavaScript
- NVD API
- RSS Feeds
- Lucide Icons

## Setup

```bash
git clone https://github.com/Rikhil777/CVETrack.git
cd CVETrack
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver