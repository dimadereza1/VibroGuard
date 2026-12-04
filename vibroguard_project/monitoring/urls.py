from django.urls import path
from . import views, desktop_api

urlpatterns = [
    path('', views.landing_view, name='landing'),
    path('sensors/', views.sensor_list_view, name='sensor_list'),
    path('sensors/add/', views.sensor_add_view, name='sensor_add'),
    path('sensors/<int:pk>/', views.sensor_detail_view, name='sensor_detail'),
    path('sensors/<int:pk>/simulate/', views.sensor_simulate_view, name='sensor_simulate'),
    path('sensors/<int:pk>/delete/', views.sensor_delete_view, name='sensor_delete'),
    path('api/telemetry/', views.telemetry_api_view, name='telemetry_api'),

    # REST API для десктопного додатку (спільна база даних)
    path('api/desktop/register/', desktop_api.desktop_register_api, name='desktop_register_api'),
    path('api/desktop/login/', desktop_api.desktop_login_api, name='desktop_login_api'),
    path('api/desktop/verify/', desktop_api.desktop_verify_api, name='desktop_verify_api'),
    path('api/desktop/resend/', desktop_api.desktop_resend_api, name='desktop_resend_api'),
    path('api/desktop/sensors/', desktop_api.desktop_sensors_list_api, name='desktop_sensors_list_api'),
    path('api/desktop/sensors/add/', desktop_api.desktop_sensor_add_api, name='desktop_sensor_add_api'),
    path('api/desktop/sensors/<int:pk>/', desktop_api.desktop_sensor_detail_api, name='desktop_sensor_detail_api'),
    path('api/desktop/sensors/<int:pk>/simulate/', desktop_api.desktop_sensor_simulate_api, name='desktop_sensor_simulate_api'),
    path('api/desktop/sensors/<int:pk>/delete/', desktop_api.desktop_sensor_delete_api, name='desktop_sensor_delete_api'),
]
