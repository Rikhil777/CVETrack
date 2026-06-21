from django.urls import path
from . import views

urlpatterns = [
    path('', views.news_dashboard, name='news_dashboard'),
]