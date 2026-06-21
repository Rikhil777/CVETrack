from django.urls import path
from . import views

urlpatterns = [
    path('cve_list/', views.cve_list, name='cve_list'),
    path('cve/<str:cve_id>/', views.cve_detail, name='cve_detail'),
    path('charts/', views.charts_view, name='charts'),
    
]