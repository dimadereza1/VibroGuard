from django import forms
from django.contrib.auth.models import User


class RegisterForm(forms.Form):
    name = forms.CharField(
        label="Ваше ім'я",
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Наприклад: Олександр',
            'autocomplete': 'name',
        })
    )
    email = forms.EmailField(
        label='Електронна пошта',
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'name@company.ua',
            'autocomplete': 'email',
        })
    )
    password = forms.CharField(
        label='Пароль',
        min_length=6,
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Мінімум 6 символів',
            'autocomplete': 'new-password',
        })
    )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists() or User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError('Користувач із цією електронною поштою вже зареєстрований.')
        return email


class LoginForm(forms.Form):
    email = forms.EmailField(
        label='Електронна пошта',
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'name@company.ua',
            'autocomplete': 'email',
        })
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Введіть пароль',
            'autocomplete': 'current-password',
        })
    )


class VerificationCodeForm(forms.Form):
    code = forms.CharField(
        label='Код підтвердження з пошти',
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-input code-input',
            'placeholder': '000000',
            'inputmode': 'numeric',
            'pattern': '[0-9]{6}',
            'maxlength': '6',
            'autocomplete': 'one-time-code',
            'autofocus': 'autofocus',
        })
    )

    def clean_code(self):
        code = self.cleaned_data['code'].strip()
        if not code.isdigit() or len(code) != 6:
            raise forms.ValidationError('Код повинен складатися рівно з 6 цифр.')
        return code
