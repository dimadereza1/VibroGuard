from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='EmailVerificationCode',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('email', models.EmailField(max_length=254, verbose_name='Електронна пошта')),
                ('code', models.CharField(max_length=6, verbose_name='Код підтвердження')),
                ('purpose', models.CharField(choices=[('register', 'Реєстрація'), ('login', 'Вхід в акаунт')], max_length=20, verbose_name='Призначення')),
                ('pending_name', models.CharField(blank=True, max_length=150, verbose_name="Ім'я (для реєстрації)")),
                ('pending_password_hash', models.CharField(blank=True, max_length=255, verbose_name='Хеш пароля')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Створено')),
                ('is_used', models.BooleanField(default=False, verbose_name='Використано')),
            ],
            options={
                'verbose_name': 'Код підтвердження пошти',
                'verbose_name_plural': 'Коди підтвердження пошти',
                'ordering': ['-created_at'],
            },
        ),
    ]
