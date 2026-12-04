import json
import random
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.core import signing
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from accounts.forms import LoginForm, RegisterForm, VerificationCodeForm
from accounts.models import EmailVerificationCode
from accounts.views import _send_verification_email
from .forms import AddSensorForm
from .models import Sensor, SensorReading

TOKEN_SALT = 'vibroguard-desktop-auth-v1'
TOKEN_MAX_AGE = 60 * 60 * 24 * 30  # 30 днів


def _parse_json(request):
    try:
        return json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None


def _extract_first_error(form):
    for field, errors in form.errors.items():
        if errors:
            return str(errors[0])
    return 'Перевірте правильність заповнення полів.'


def _make_auth_token(user: User) -> str:
    return signing.dumps({'user_id': user.id}, salt=TOKEN_SALT)


def _get_authenticated_user(request):
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return None
    token = auth_header[7:].strip()
    if not token:
        return None
    try:
        data = signing.loads(token, salt=TOKEN_SALT, max_age=TOKEN_MAX_AGE)
        user_id = data.get('user_id')
        return User.objects.filter(id=user_id).first()
    except signing.BadSignature:
        return None


def _serialize_sensor(sensor: Sensor, include_readings: bool = False) -> dict:
    data = {
        'id': sensor.id,
        'name': sensor.name,
        'serial_number': sensor.serial_number,
        'location': sensor.location,
        'api_token': str(sensor.api_token),
        'vibration': round(float(sensor.vibration), 1),
        'voltage': round(float(sensor.voltage), 1),
        'sound_level': round(float(sensor.sound_level), 1),
        'warning_threshold': round(float(sensor.warning_threshold), 1),
        'critical_threshold': round(float(sensor.critical_threshold), 1),
        'status_code': sensor.status_code,
        'status_label': sensor.status_label,
        'vibration_percent': sensor.vibration_percent,
        'warning_marker_percent': sensor.warning_marker_percent,
        'is_online': sensor.is_online,
        'updated_at': sensor.updated_at.strftime('%d.%m.%Y %H:%M:%S'),
    }
    if include_readings:
        readings = list(sensor.readings.all()[:20])[::-1]
        data['readings'] = [
            {
                'time': r.recorded_at.strftime('%H:%M:%S'),
                'vibration': round(float(r.vibration), 2),
                'voltage': round(float(r.voltage), 2),
                'sound_level': round(float(r.sound_level), 2),
            }
            for r in readings
        ]
    return data


@csrf_exempt
@require_POST
def desktop_register_api(request):
    payload = _parse_json(request)
    if payload is None:
        return JsonResponse({'status': 'error', 'message': 'Невалідний JSON запит.'}, status=400)

    form = RegisterForm(payload)
    if not form.is_valid():
        return JsonResponse({'status': 'error', 'message': _extract_first_error(form)}, status=400)

    name = form.cleaned_data['name'].strip()
    email = form.cleaned_data['email']
    password = form.cleaned_data['password']

    code = EmailVerificationCode.generate_code()
    verification = EmailVerificationCode.objects.create(
        email=email,
        code=code,
        purpose='register',
        pending_name=name,
        pending_password_hash=make_password(password),
    )
    try:
        _send_verification_email(email, code, 'register')
    except Exception as exc:
        return JsonResponse({'status': 'error', 'message': f'Помилка відправки листа: {exc}'}, status=500)

    return JsonResponse({
        'status': 'ok',
        'verification_id': verification.id,
        'email': email,
        'purpose': 'register',
        'is_console_email': 'console' in settings.EMAIL_BACKEND.lower(),
    })


@csrf_exempt
@require_POST
def desktop_login_api(request):
    payload = _parse_json(request)
    if payload is None:
        return JsonResponse({'status': 'error', 'message': 'Невалідний JSON запит.'}, status=400)

    form = LoginForm(payload)
    if not form.is_valid():
        return JsonResponse({'status': 'error', 'message': _extract_first_error(form)}, status=400)

    email = form.cleaned_data['email'].strip().lower()
    password = form.cleaned_data['password']

    user = User.objects.filter(email__iexact=email).first()
    if user is None or not user.check_password(password):
        return JsonResponse({'status': 'error', 'message': 'Невірна електронна пошта або пароль.'}, status=401)

    code = EmailVerificationCode.generate_code()
    verification = EmailVerificationCode.objects.create(
        email=user.email,
        code=code,
        purpose='login',
    )
    try:
        _send_verification_email(user.email, code, 'login')
    except Exception as exc:
        return JsonResponse({'status': 'error', 'message': f'Помилка відправки листа: {exc}'}, status=500)

    return JsonResponse({
        'status': 'ok',
        'verification_id': verification.id,
        'email': user.email,
        'purpose': 'login',
        'is_console_email': 'console' in settings.EMAIL_BACKEND.lower(),
    })


@csrf_exempt
@require_POST
def desktop_verify_api(request):
    payload = _parse_json(request)
    if payload is None:
        return JsonResponse({'status': 'error', 'message': 'Невалідний JSON запит.'}, status=400)

    verification_id = payload.get('verification_id')
    if not verification_id:
        return JsonResponse({'status': 'error', 'message': 'Відсутній ідентифікатор сесії підтвердження.'}, status=400)

    verification = EmailVerificationCode.objects.filter(id=verification_id).first()
    if not verification:
        return JsonResponse({'status': 'error', 'message': 'Запит підтвердження не знайдено.'}, status=404)

    form = VerificationCodeForm({'code': str(payload.get('code', '')).strip()})
    if not form.is_valid():
        return JsonResponse({'status': 'error', 'message': _extract_first_error(form)}, status=400)

    if not verification.is_valid():
        return JsonResponse(
            {'status': 'error', 'message': 'Термін дії коду вичерпано або він вже використаний. Надішліть новий код.'},
            status=400
        )

    if form.cleaned_data['code'] != verification.code:
        return JsonResponse({'status': 'error', 'message': 'Невірний 6-значний код підтвердження.'}, status=400)

    verification.is_used = True
    verification.save(update_fields=['is_used'])

    if verification.purpose == 'register':
        user = User.objects.filter(email__iexact=verification.email).first()
        if not user:
            user = User.objects.create(
                username=verification.email,
                email=verification.email,
                first_name=verification.pending_name,
                password=verification.pending_password_hash,
            )
    else:
        user = User.objects.filter(email__iexact=verification.email).first()
        if not user:
            return JsonResponse({'status': 'error', 'message': 'Користувача не знайдено.'}, status=404)

    token = _make_auth_token(user)
    return JsonResponse({
        'status': 'ok',
        'token': token,
        'user': {
            'id': user.id,
            'name': user.first_name or user.email,
            'email': user.email,
        }
    })


@csrf_exempt
@require_POST
def desktop_resend_api(request):
    payload = _parse_json(request)
    if payload is None:
        return JsonResponse({'status': 'error', 'message': 'Невалідний JSON запит.'}, status=400)

    verification_id = payload.get('verification_id')
    old_verification = EmailVerificationCode.objects.filter(id=verification_id).first()
    if not old_verification:
        return JsonResponse({'status': 'error', 'message': 'Попередній запит підтвердження не знайдено.'}, status=404)

    old_verification.is_used = True
    old_verification.save(update_fields=['is_used'])

    new_code = EmailVerificationCode.generate_code()
    new_verification = EmailVerificationCode.objects.create(
        email=old_verification.email,
        code=new_code,
        purpose=old_verification.purpose,
        pending_name=old_verification.pending_name,
        pending_password_hash=old_verification.pending_password_hash,
    )
    try:
        _send_verification_email(new_verification.email, new_code, new_verification.purpose)
    except Exception as exc:
        return JsonResponse({'status': 'error', 'message': f'Помилка відправки листа: {exc}'}, status=500)

    return JsonResponse({
        'status': 'ok',
        'verification_id': new_verification.id,
        'email': new_verification.email,
    })


@require_GET
def desktop_sensors_list_api(request):
    user = _get_authenticated_user(request)
    if not user:
        return JsonResponse({'status': 'error', 'message': 'Потрібна авторизація.'}, status=401)

    sensors = Sensor.objects.filter(owner=user)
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

    return JsonResponse({
        'status': 'ok',
        'summary': {
            'total_count': total_count,
            'critical_count': critical_count,
            'warning_count': warning_count,
            'overall_state': overall_state,
            'overall_label': overall_label,
        },
        'sensors': [_serialize_sensor(s) for s in sensors],
    })


@csrf_exempt
@require_POST
def desktop_sensor_add_api(request):
    user = _get_authenticated_user(request)
    if not user:
        return JsonResponse({'status': 'error', 'message': 'Потрібна авторизація.'}, status=401)

    payload = _parse_json(request)
    if payload is None:
        return JsonResponse({'status': 'error', 'message': 'Невалідний JSON запит.'}, status=400)

    form = AddSensorForm(payload)
    if not form.is_valid():
        return JsonResponse({'status': 'error', 'message': _extract_first_error(form)}, status=400)

    sensor = form.save(commit=False)
    sensor.owner = user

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

    return JsonResponse({
        'status': 'ok',
        'sensor': _serialize_sensor(sensor, include_readings=True),
    })


@require_GET
def desktop_sensor_detail_api(request, pk):
    user = _get_authenticated_user(request)
    if not user:
        return JsonResponse({'status': 'error', 'message': 'Потрібна авторизація.'}, status=401)

    sensor = Sensor.objects.filter(pk=pk, owner=user).first()
    if not sensor:
        return JsonResponse({'status': 'error', 'message': 'Датчик не знайдено.'}, status=404)

    return JsonResponse({
        'status': 'ok',
        'sensor': _serialize_sensor(sensor, include_readings=True),
    })


@csrf_exempt
@require_POST
def desktop_sensor_simulate_api(request, pk):
    user = _get_authenticated_user(request)
    if not user:
        return JsonResponse({'status': 'error', 'message': 'Потрібна авторизація.'}, status=401)

    sensor = Sensor.objects.filter(pk=pk, owner=user).first()
    if not sensor:
        return JsonResponse({'status': 'error', 'message': 'Датчик не знайдено.'}, status=404)

    payload = _parse_json(request) or {}
    mode = payload.get('mode', 'normal')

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

    return JsonResponse({
        'status': 'ok',
        'sensor': _serialize_sensor(sensor, include_readings=True),
    })


@csrf_exempt
@require_POST
def desktop_sensor_delete_api(request, pk):
    user = _get_authenticated_user(request)
    if not user:
        return JsonResponse({'status': 'error', 'message': 'Потрібна авторизація.'}, status=401)

    sensor = Sensor.objects.filter(pk=pk, owner=user).first()
    if not sensor:
        return JsonResponse({'status': 'error', 'message': 'Датчик не знайдено.'}, status=404)

    sensor.delete()
    return JsonResponse({'status': 'ok'})
