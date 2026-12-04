import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Sensor',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120, verbose_name='Назва датчика')),
                ('serial_number', models.CharField(max_length=64, unique=True, verbose_name='Серійний номер / ID')),
                ('location', models.CharField(blank=True, default='Лінія А · Промисловий вузол', max_length=150, verbose_name='Місце встановлення')),
                ('api_token', models.UUIDField(default=uuid.uuid4, editable=False, unique=True, verbose_name='API токен пристрою')),
                ('vibration', models.FloatField(default=0.0, verbose_name='Вібрація (мм/с)')),
                ('voltage', models.FloatField(default=220.0, verbose_name='Напруга (В)')),
                ('sound_level', models.FloatField(default=48.0, verbose_name='Звук (дБ)')),
                ('warning_threshold', models.FloatField(default=4.5, verbose_name='Поріг попередження (мм/с)')),
                ('critical_threshold', models.FloatField(default=7.1, verbose_name='Аварійний поріг (мм/с)')),
                ('is_online', models.BooleanField(default=True, verbose_name='Онлайн')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Дата додавання')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Останнє оновлення')),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sensors', to=settings.AUTH_USER_MODEL, verbose_name='Користувач (власник)')),
            ],
            options={
                'verbose_name': 'Датчик',
                'verbose_name_plural': 'Датчики',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='SensorReading',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('vibration', models.FloatField(verbose_name='Вібрація (мм/с)')),
                ('voltage', models.FloatField(verbose_name='Напруга (В)')),
                ('sound_level', models.FloatField(verbose_name='Звук (дБ)')),
                ('recorded_at', models.DateTimeField(auto_now_add=True, verbose_name='Час вимірювання')),
                ('sensor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='readings', to='monitoring.sensor', verbose_name='Датчик')),
            ],
            options={
                'verbose_name': 'Показник датчика',
                'verbose_name_plural': 'Історія показників',
                'ordering': ['-recorded_at'],
            },
        ),
    ]
