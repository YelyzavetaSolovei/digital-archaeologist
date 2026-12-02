import os
import sys

REQUIRED = ["ARCHAEOLOGIST_MAPS_KEY", "DATABASE_URL"]
OPTIONAL = {"APP_MODE": "development"}


def load_config() -> dict:
    missing = [name for name in REQUIRED if not os.environ.get(name)]
    if missing:
        # називаємо змінні, але ніколи не друкуємо значень
        sys.exit(f"Не задано змінні середовища: {', '.join(missing)}. "
                 "Скопіюйте .env.example у .env і заповніть значення.")
    config = {name: os.environ[name] for name in REQUIRED}
    for name, default in OPTIONAL.items():
        config[name] = os.environ.get(name, default)
    return config
