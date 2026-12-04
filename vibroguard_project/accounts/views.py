from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LoginForm, RegisterForm, VerificationCodeForm
from .models import EmailVerificationCode


def _send_verification_email(email: str, code: str, purpose: str):
    action_text = 'завершення реєстрації' if purpose == 'register' else 'підтвердження входу в акаунт'
    subject = f'VibroGuard — Код підтвердження: {code}'
    message = (
        f'Вітаємо у VibroGuard IoT!\n\n'
        f'Ваш код для {action_text}: {code}\n'
        f'Код дійсний протягом 10 хвилин.\n\n'
        f'Якщо ви не робили цей запит, просто проігноруйте цей лист.'
    )
    print(f"\n{'='*54}\n[EMAIL VERIFICATION] Пошта: {email} | Код: {code} ({action_text})\n{'='*54}\n")
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False,
    )


def register_view(request):
    if request.user.is_authenticated:
        return redirect('sensor_list')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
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
            _send_verification_email(email, code, 'register')
            request.session['verification_id'] = verification.id
            messages.info(request, f'Код підтвердження надіслано на {email}.')
            return redirect('verify_code')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('sensor_list')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email'].strip().lower()
            password = form.cleaned_data['password']

            user = User.objects.filter(email__iexact=email).first()
            if user is not None and user.check_password(password):
                code = EmailVerificationCode.generate_code()
                verification = EmailVerificationCode.objects.create(
                    email=user.email,
                    code=code,
                    purpose='login',
                )
                _send_verification_email(user.email, code, 'login')
                request.session['verification_id'] = verification.id
                messages.info(request, f'Код для входу надіслано на {user.email}.')
                return redirect('verify_code')
            else:
                form.add_error(None, 'Невірна електронна пошта або пароль.')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def verify_code_view(request):
    verification_id = request.session.get('verification_id')
    if not verification_id:
        messages.warning(request, 'Сесія підтвердження закінчилася. Спробуйте ще раз.')
        return redirect('login')

    verification = get_object_or_404(EmailVerificationCode, id=verification_id)

    if request.method == 'POST':
        form = VerificationCodeForm(request.POST)
        if form.is_valid():
            entered_code = form.cleaned_data['code']
            if not verification.is_valid():
                form.add_error('code', 'Термін дії коду вичерпано або він вже використаний. Надішліть новий код.')
            elif entered_code != verification.code:
                form.add_error('code', 'Невірний код підтвердження. Перевірте пошту та спробуйте ще раз.')
            else:
                verification.is_used = True
                verification.save(update_fields=['is_used'])
                request.session.pop('verification_id', None)

                if verification.purpose == 'register':
                    if User.objects.filter(email__iexact=verification.email).exists():
                        user = User.objects.get(email__iexact=verification.email)
                    else:
                        user = User.objects.create(
                            username=verification.email,
                            email=verification.email,
                            first_name=verification.pending_name,
                            password=verification.pending_password_hash,
                        )
                    login(request, user)
                    messages.success(request, f'Вітаємо, {user.first_name or user.email}! Акаунт успішно створено.')
                    return redirect('sensor_list')

                elif verification.purpose == 'login':
                    user = User.objects.filter(email__iexact=verification.email).first()
                    if user:
                        login(request, user)
                        messages.success(request, f'З поверненням, {user.first_name or user.email}!')
                        return redirect('sensor_list')
                    messages.error(request, 'Користувача не знайдено.')
                    return redirect('login')
    else:
        form = VerificationCodeForm()

    is_console_email = 'console' in settings.EMAIL_BACKEND.lower()

    return render(request, 'accounts/verify_code.html', {
        'form': form,
        'verification': verification,
        'is_console_email': is_console_email,
    })


def resend_code_view(request):
    if request.method != 'POST':
        return redirect('verify_code')

    verification_id = request.session.get('verification_id')
    if not verification_id:
        return redirect('login')

    old_verification = get_object_or_404(EmailVerificationCode, id=verification_id)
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
    _send_verification_email(new_verification.email, new_code, new_verification.purpose)
    request.session['verification_id'] = new_verification.id
    messages.success(request, f'Новий 6-значний код надіслано на {new_verification.email}.')
    return redirect('verify_code')


def logout_view(request):
    logout(request)
    messages.info(request, 'Ви вийшли з облікового запису.')
    return redirect('landing')
