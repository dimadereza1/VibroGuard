import random
from datetime import timedelta
from django.db import models
from django.utils import timezone


class EmailVerificationCode(models.Model):
    PURPOSE_CHOICES = [
        ('register', 'Реєстрація'),
        ('login', 'Вхід в акаунт'),
    ]

    email = models.EmailField(verbose_name='Електронна пошта')
    code = models.CharField(max_length=6, verbose_name='Код підтвердження')
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, verbose_name='Призначення')
    pending_name = models.CharField(max_length=150, blank=True, verbose_name="Ім'я (для реєстрації)")
    pending_password_hash = models.CharField(max_length=255, blank=True, verbose_name='Хеш пароля')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Створено')
    is_used = models.BooleanField(default=False, verbose_name='Використано')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Код підтвердження пошти'
        verbose_name_plural = 'Коди підтвердження пошти'

    def __str__(self):
        return f"{self.email} ({self.get_purpose_display()}) — {self.code}"

    @staticmethod
    def generate_code():
        return f"{random.randint(100000, 999999)}"

    def is_valid(self):
        if self.is_used:
            return False
        return (timezone.now() - self.created_at) <= timedelta(minutes=10)
