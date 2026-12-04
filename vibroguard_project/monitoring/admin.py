from django.contrib import admin
from .models import Sensor, SensorReading


@admin.register(Sensor)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('name', 'serial_number', 'owner', 'vibration', 'voltage', 'sound_level', 'is_online', 'updated_at')
    list_filter = ('is_online', 'created_at')
    search_fields = ('name', 'serial_number', 'owner__email', 'owner__first_name')
    readonly_fields = ('api_token', 'created_at', 'updated_at')


@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ('sensor', 'vibration', 'voltage', 'sound_level', 'recorded_at')
    list_filter = ('sensor', 'recorded_at')
