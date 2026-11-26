from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('verify/', views.verify_code_view, name='verify_code'),
    path('verify/resend/', views.resend_code_view, name='resend_code'),
    path('logout/', views.logout_view, name='logout'),
]
