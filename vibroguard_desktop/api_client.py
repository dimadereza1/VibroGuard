import json
import os
import requests

SESSION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "session.json")


class ApiError(Exception):
    pass


class VibroGuardClient:
    def __init__(self):
        self.server_url = "http://127.0.0.1:8000"
        self.token = None
        self.user = None
        self.theme = "dark"
        self.load_session()

    def load_session(self):
        if os.path.exists(SESSION_FILE):
            try:
                with open(SESSION_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.server_url = data.get("server_url", "http://127.0.0.1:8000").rstrip("/")
                self.token = data.get("token")
                self.user = data.get("user")
                self.theme = data.get("theme", "dark")
            except Exception:
                pass

    def save_session(self):
        data = {
            "server_url": self.server_url.rstrip("/"),
            "token": self.token,
            "user": self.user,
            "theme": self.theme,
        }
        try:
            with open(SESSION_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def set_server_url(self, url: str):
        cleaned = url.strip().rstrip("/")
        if cleaned and not cleaned.startswith(("http://", "https://")):
            cleaned = "http://" + cleaned
        if cleaned:
            self.server_url = cleaned
            self.save_session()

    def set_theme(self, theme_name: str):
        self.theme = theme_name
        self.save_session()

    @property
    def is_authenticated(self) -> bool:
        return bool(self.token and self.user)

    def logout(self):
        self.token = None
        self.user = None
        self.save_session()

    def _request(self, method: str, endpoint: str, payload: dict | None = None, auth: bool = False) -> dict:
        url = f"{self.server_url}{endpoint}"
        headers = {"Content-Type": "application/json"}
        if auth and self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        try:
            if method == "GET":
                resp = requests.get(url, headers=headers, timeout=12)
            else:
                resp = requests.post(url, json=payload or {}, headers=headers, timeout=15)
        except requests.exceptions.ConnectionError:
            raise ApiError(
                f"Не вдалося підключитися до сервера ({self.server_url}).\n"
                "Переконайтеся, що Django-сервер запущено."
            )
        except requests.exceptions.Timeout:
            raise ApiError("Перевищено час очікування відповіді від сервера.")
        except Exception as exc:
            raise ApiError(f"Мережева помилка: {exc}")

        try:
            data = resp.json()
        except ValueError:
            raise ApiError(f"Некоректна відповідь сервера (HTTP {resp.status_code}).")

        if resp.status_code == 401 and auth:
            self.logout()
            raise ApiError("Сесія авторизації закінчилася. Увійдіть знову.")

        if resp.status_code >= 400 or data.get("status") == "error":
            raise ApiError(data.get("message", f"Помилка сервера (HTTP {resp.status_code})"))

        return data

    def register(self, name: str, email: str, password: str) -> dict:
        return self._request("POST", "/api/desktop/register/", {
            "name": name,
            "email": email,
            "password": password,
        })

    def login(self, email: str, password: str) -> dict:
        return self._request("POST", "/api/desktop/login/", {
            "email": email,
            "password": password,
        })

    def verify_code(self, verification_id: int, code: str) -> dict:
        data = self._request("POST", "/api/desktop/verify/", {
            "verification_id": verification_id,
            "code": code,
        })
        self.token = data.get("token")
        self.user = data.get("user")
        self.save_session()
        return data

    def resend_code(self, verification_id: int) -> dict:
        return self._request("POST", "/api/desktop/resend/", {
            "verification_id": verification_id,
        })

    def get_sensors(self) -> dict:
        return self._request("GET", "/api/desktop/sensors/", auth=True)

    def add_sensor(self, name: str, serial_number: str, location: str,
                   warning_threshold: float, critical_threshold: float, generate_demo_data: bool) -> dict:
        return self._request("POST", "/api/desktop/sensors/add/", {
            "name": name,
            "serial_number": serial_number,
            "location": location,
            "warning_threshold": warning_threshold,
            "critical_threshold": critical_threshold,
            "generate_demo_data": generate_demo_data,
        }, auth=True)

    def get_sensor_detail(self, sensor_id: int) -> dict:
        return self._request("GET", f"/api/desktop/sensors/{sensor_id}/", auth=True)

    def simulate_sensor(self, sensor_id: int, mode: str) -> dict:
        return self._request("POST", f"/api/desktop/sensors/{sensor_id}/simulate/", {
            "mode": mode,
        }, auth=True)

    def delete_sensor(self, sensor_id: int) -> dict:
        return self._request("POST", f"/api/desktop/sensors/{sensor_id}/delete/", {}, auth=True)
