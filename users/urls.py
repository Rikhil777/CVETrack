from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/',    views.login_view,    name='login'),
    path('logout/',   views.logout_view,   name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    path('watchlist/',                  views.watchlist_view,   name='watchlist'),
    path('watchlist/add/<str:cve_id>/', views.watchlist_add,    name='watchlist_add'),
    path('watchlist/add-temp/', views.watchlist_add_temp, name='watchlist_add_temp'),
    path('watchlist/remove/<int:pk>/',  views.watchlist_remove, name='watchlist_remove'),
    path('edit-profile/',     views.edit_profile,         name='edit_profile'),      # ← new
    path('change-password/',  views.change_password,      name='change_password'), 
]