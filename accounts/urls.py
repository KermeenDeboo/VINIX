
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register_view, name='register'),

    path('login/', views.login_view, name='login'),

    path(
        'verify-email/<uidb64>/<token>/',
        views.verify_email_view,
        name='verify_email'
    ),

    path('dashboard/', views.dashboard_view, name='dashboard'),

    path('logout/', views.logout_view, name='logout'),
]
