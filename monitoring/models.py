import uuid
from django.contrib.auth.models import User
from django.db import models


class Sensor(models.Model):
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sensors',
        verbose_name='Користувач (власник)'
    )
    name = models.CharField(max_length=120, verbose_name='Назва датчика')
    serial_number = models.CharField(max_length=64, unique=True, verbose_name='Серійний номер / ID')
    location = models.CharField(
        max_length=150,
        blank=True,
        default='Лінія А · Промисловий вузол',
        verbose_name='Місце встановлення'
    )
    api_token = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
        verbose_name='API токен пристрою'
    )

    # Поточні показники датчика
    vibration = models.FloatField(default=0.0, verbose_name='Вібрація (мм/с)')
    voltage = models.FloatField(default=220.0, verbose_name='Напруга (В)')
    sound_level = models.FloatField(default=48.0, verbose_name='Звук (дБ)')

    # Пороги вібрації (як на скріншоті налаштувань: 4.5 та 7.1 мм/с)
    warning_threshold = models.FloatField(default=4.5, verbose_name='Поріг попередження (мм/с)')
    critical_threshold = models.FloatField(default=7.1, verbose_name='Аварійний поріг (мм/с)')

    is_online = models.BooleanField(default=True, verbose_name='Онлайн')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата додавання')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Останнє оновлення')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Датчик'
        verbose_name_plural = 'Датчики'

    def __str__(self):
        return f"{self.name} ({self.serial_number})"

    @property
    def status_code(self):
        if self.vibration >= self.critical_threshold:
            return 'critical'
        if self.vibration >= self.warning_threshold:
            return 'warning'
        return 'normal'

    @property
    def status_label(self):
        mapping = {
            'critical': 'Аварія',
            'warning': 'Попередження',
            'normal': 'Норма',
        }
        return mapping[self.status_code]

    @property
    def vibration_percent(self):
        pct = (self.vibration / 10.0) * 100.0
        return round(min(max(pct, 2.0), 100.0), 1)

    @property
    def warning_marker_percent(self):
        pct = (self.warning_threshold / 10.0) * 100.0
        return round(min(max(pct, 5.0), 95.0), 1)


class SensorReading(models.Model):
    sensor = models.ForeignKey(
        Sensor,
        on_delete=models.CASCADE,
        related_name='readings',
        verbose_name='Датчик'
    )
    vibration = models.FloatField(verbose_name='Вібрація (мм/с)')
    voltage = models.FloatField(verbose_name='Напруга (В)')
    sound_level = models.FloatField(verbose_name='Звук (дБ)')
    recorded_at = models.DateTimeField(auto_now_add=True, verbose_name='Час вимірювання')

    class Meta:
        ordering = ['-recorded_at']
        verbose_name = 'Показник датчика'
        verbose_name_plural = 'Історія показників'

    def __str__(self):
        return f"{self.sensor.name} @ {self.recorded_at:%H:%M:%S}"
