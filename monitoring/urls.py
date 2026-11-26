from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_view, name='landing'),
    path('sensors/', views.sensor_list_view, name='sensor_list'),
    path('sensors/add/', views.sensor_add_view, name='sensor_add'),
    path('sensors/<int:pk>/', views.sensor_detail_view, name='sensor_detail'),
    path('sensors/<int:pk>/simulate/', views.sensor_simulate_view, name='sensor_simulate'),
    path('sensors/<int:pk>/delete/', views.sensor_delete_view, name='sensor_delete'),
    path('api/telemetry/', views.telemetry_api_view, name='telemetry_api'),
]
