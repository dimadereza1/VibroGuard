# VibroGuard IoT — Платформа моніторингу промислового обладнання

Веб-система на **Django** для моніторингу стану промислових двигунів та обладнання в реальному часі (вібрація, напруга, рівень звуку) з темним індустріальним інтерфейсом.

## Швидкий запуск

1. **Розпакуйте архів** та перейдіть у папку проєкту:
   ```bash
   cd vibroguard_project
   ```

2. **Створіть та активуйте віртуальне середовище (рекомендовано):**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux / macOS:
   source venv/bin/activate
   ```

3. **Встановіть залежності:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Виконайте міграції бази даних:**
   ```bash
   python manage.py migrate
   ```

5. **Запустіть локальний сервер:**
   ```bash
   python manage.py runserver
   ```

6. Відкрийте у браузері: **http://127.0.0.1:8000/**

## Підтвердження пошти кодом (Реєстрація та Вхід)
- За замовчуванням у `vibroguard/settings.py` увімкнено `console.EmailBackend` — 6-значний код підтвердження миттєво виводиться у консоль (термінал), де запущено `runserver`.
- Щоб надсилати реальні листи на Gmail, розкоментуйте блок `SMTP` у файлі `vibroguard/settings.py` та вкажіть свою пошту і пароль додатка Google (App Password).

## Підключення фізичного датчика (REST API)
Кожен створений датчик має унікальний `serial_number` та `api_token`. Мікроконтролер (ESP32 / STM32 / Raspberry Pi) може передавати телеметрію POST-запитом на `/api/telemetry/`:

```json
{
  "serial_number": "SNS-2026-001",
  "api_token": "ваш-uuid-токен-датчика",
  "vibration": 2.4,
  "voltage": 221.5,
  "sound_level": 56.0
}
```
