from django import forms
from .models import Sensor


class AddSensorForm(forms.ModelForm):
    generate_demo_data = forms.BooleanField(
        required=False,
        initial=True,
        label='Згенерувати початкові тестові показники (для перевірки інтерфейсу до підключення плати)'
    )

    class Meta:
        model = Sensor
        fields = ['name', 'serial_number', 'location', 'warning_threshold', 'critical_threshold']
        labels = {
            'name': 'Назва датчика',
            'serial_number': 'Серійний номер пристрою (S/N)',
            'location': 'Обладнання / Лінія встановлення',
            'warning_threshold': 'Поріг попередження вібрації (мм/с)',
            'critical_threshold': 'Аварійний поріг вібрації (мм/с)',
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Наприклад: Motor 01 — Насосна станція',
            }),
            'serial_number': forms.TextInput(attrs={
                'class': 'form-input mono-input',
                'placeholder': 'Наприклад: SNS-2026-001',
                'id': 'id_serial_number',
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Наприклад: Лінія А · Конвеєр 02',
            }),
            'warning_threshold': forms.NumberInput(attrs={
                'class': 'form-input',
                'step': '0.1',
                'min': '0.1',
            }),
            'critical_threshold': forms.NumberInput(attrs={
                'class': 'form-input',
                'step': '0.1',
                'min': '0.2',
            }),
        }

    def clean_serial_number(self):
        sn = self.cleaned_data['serial_number'].strip().upper()
        if Sensor.objects.filter(serial_number__iexact=sn).exists():
            raise forms.ValidationError('Датчик із таким серійним номером вже привʼязаний у системі.')
        return sn

    def clean(self):
        cleaned = super().clean()
        warn = cleaned.get('warning_threshold')
        crit = cleaned.get('critical_threshold')
        if warn is not None and crit is not None and warn >= crit:
            self.add_error('critical_threshold', 'Аварійний поріг має бути більшим за поріг попередження.')
        return cleaned
