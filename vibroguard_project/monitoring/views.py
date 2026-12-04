import json
import random
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .forms import AddSensorForm
from .models import Sensor, SensorReading


def landing_view(request):
    return render(request, 'landing.html')


@login_required
def sensor_list_view(request):
    sensors = Sensor.objects.filter(owner=request.user)
    total_count = sensors.count()
    critical_count = sum(1 for s in sensors if s.status_code == 'critical')
    warning_count = sum(1 for s in sensors if s.status_code == 'warning')

    if critical_count > 0:
        overall_state = 'critical'
        overall_label = 'Критичний стан'
    elif warning_count > 0:
        overall_state = 'warning'
        overall_label = 'Потребує уваги'
    else:
        overall_state = 'normal'
        overall_label = 'Система в нормі'

    context = {
        'sensors': sensors,
        'total_count': total_count,
        'critical_count': critical_count,
        'warning_count': warning_count,
        'overall_state': overall_state,
        'overall_label': overall_label,
    }
    return render(request, 'monitoring/sensor_list.html', context)


@login_required
def sensor_detail_view(request, pk):
    sensor = get_object_or_404(Sensor, pk=pk, owner=request.user)
    recent_readings = list(sensor.readings.all()[:20])[::-1]

    chart_labels = [r.recorded_at.strftime('%H:%M:%S') for r in recent_readings]
    chart_vibration = [r.vibration for r in recent_readings]
    chart_voltage = [r.voltage for r in recent_readings]
    chart_sound = [r.sound_level for r in recent_readings]

    context = {
        'sensor': sensor,
        'recent_readings': recent_readings[::-1][:10],
        'chart_labels_json': json.dumps(chart_labels),
        'chart_vibration_json': json.dumps(chart_vibration),
        'chart_voltage_json': json.dumps(chart_voltage),
        'chart_sound_json': json.dumps(chart_sound),
    }
    return render(request, 'monitoring/sensor_detail.html', context)


@login_required
def sensor_add_view(request):
    if request.method == 'POST':
        form = AddSensorForm(request.POST)
        if form.is_valid():
            sensor = form.save(commit=False)
            sensor.owner = request.user

            if form.cleaned_data.get('generate_demo_data'):
                vib = round(random.uniform(1.8, 3.6), 1)
                volt = round(random.uniform(218.0, 226.0), 1)
                snd = round(random.uniform(52.0, 66.0), 1)
                sensor.vibration = vib
                sensor.voltage = volt
                sensor.sound_level = snd
                sensor.save()

                for _ in range(8):
                    SensorReading.objects.create(
                        sensor=sensor,
                        vibration=round(max(0.4, vib + random.uniform(-0.5, 0.5)), 1),
                        voltage=round(volt + random.uniform(-2.5, 2.5), 1),
                        sound_level=round(snd + random.uniform(-3.0, 3.0), 1),
                    )
            else:
                sensor.vibration = 0.0
                sensor.voltage = 0.0
                sensor.sound_level = 0.0
                sensor.save()

            messages.success(request, f'Датчик «{sensor.name}» ({sensor.serial_number}) успішно додано до вашого акаунта.')
            return redirect('sensor_detail', pk=sensor.pk)
    else:
        suggested_sn = f"SNS-2026-{random.randint(100, 999)}"
        form = AddSensorForm(initial={'serial_number': suggested_sn})

    return render(request, 'monitoring/sensor_add.html', {'form': form})


@login_required
@require_POST
def sensor_simulate_view(request, pk):
    sensor = get_object_or_404(Sensor, pk=pk, owner=request.user)
    mode = request.POST.get('mode', 'random')

    if mode == 'warning':
        vib = round(random.uniform(sensor.warning_threshold + 0.2, sensor.critical_threshold - 0.3), 1)
        volt = round(random.uniform(208.0, 214.0), 1)
        snd = round(random.uniform(72.0, 81.0), 1)
    elif mode == 'critical':
        vib = round(random.uniform(sensor.critical_threshold + 0.3, 9.4), 1)
        volt = round(random.uniform(195.0, 205.0), 1)
        snd = round(random.uniform(85.0, 96.0), 1)
    else:
        vib = round(random.uniform(1.6, 3.9), 1)
        volt = round(random.uniform(219.0, 225.0), 1)
        snd = round(random.uniform(50.0, 64.0), 1)

    sensor.vibration = vib
    sensor.voltage = volt
    sensor.sound_level = snd
    sensor.is_online = True
    sensor.save(update_fields=['vibration', 'voltage', 'sound_level', 'is_online', 'updated_at'])

    SensorReading.objects.create(
        sensor=sensor,
        vibration=vib,
        voltage=volt,
        sound_level=snd,
    )
    messages.success(request, f'Отримано нові показники: вібрація {vib} мм/с, напруга {volt} В, звук {snd} дБ.')
    return redirect('sensor_detail', pk=sensor.pk)


@login_required
@require_POST
def sensor_delete_view(request, pk):
    sensor = get_object_or_404(Sensor, pk=pk, owner=request.user)
    name = sensor.name
    sensor.delete()
    messages.info(request, f'Датчик «{name}» видалено з вашого акаунта.')
    return redirect('sensor_list')


@csrf_exempt
@require_POST
def telemetry_api_view(request):
    '''
    REST API endpoint для підключення реального фізичного датчика (ESP32 / Python / Raspberry Pi).
    '''
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'status': 'error', 'message': 'Невалідний JSON'}, status=400)

    serial_number = str(payload.get('serial_number', '')).strip().upper()
    api_token = str(payload.get('api_token', '')).strip()

    if not serial_number or not api_token:
        return JsonResponse(
            {'status': 'error', 'message': 'Потрібно передати serial_number та api_token'},
            status=400
        )

    sensor = Sensor.objects.filter(serial_number__iexact=serial_number).first()
    if not sensor or str(sensor.api_token) != api_token:
        return JsonResponse(
            {'status': 'error', 'message': 'Невірний серійний номер або API токен'},
            status=403
        )

    try:
        vibration = round(float(payload.get('vibration', sensor.vibration)), 2)
        voltage = round(float(payload.get('voltage', sensor.voltage)), 2)
        sound_level = round(float(payload.get('sound_level', sensor.sound_level)), 2)
    except (TypeError, ValueError):
        return JsonResponse(
            {'status': 'error', 'message': 'Показники vibration, voltage, sound_level мають бути числами'},
            status=400
        )

    sensor.vibration = vibration
    sensor.voltage = voltage
    sensor.sound_level = sound_level
    sensor.is_online = True
    sensor.save(update_fields=['vibration', 'voltage', 'sound_level', 'is_online', 'updated_at'])

    SensorReading.objects.create(
        sensor=sensor,
        vibration=vibration,
        voltage=voltage,
        sound_level=sound_level,
    )

    return JsonResponse({
        'status': 'ok',
        'sensor': sensor.serial_number,
        'state': sensor.status_code,
        'state_label': sensor.status_label,
    })
