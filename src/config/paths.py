from pathlib import Path
from kivy.utils import platform
from platformdirs import user_data_dir, user_config_dir

APP_NAME = "Marsbeat"
APP_AUTHOR = "Marsbeat"

# --- 1. Read-only ресурсы (внутри пакета / бандла) ---
# После сборки PyInstaller/Buildozer __file__ указывает внутрь распакованного бандла,
# поэтому путь считаем от этого модуля.
SRC_DIR = Path(__file__).resolve().parent.parent          # .../src
ASSETS_DIR = SRC_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
ICONS_DIR = ASSETS_DIR / "icons"
IMAGES_DIR = ASSETS_DIR / "images"
TEMPLATES_DIR = SRC_DIR / "presentation" / "templates"
MIGRATIONS_DIR = SRC_DIR / "data" / "db" / "migrations"

# --- 2. Writable runtime-директории ---
def _writable_base() -> Path:
    if platform == "android":
        # На Android App.user_data_dir доступен только после старта приложения.
        # До старта используем android.storage или переменную окружения.
        # Проще всего: резолвить лениво (см. get_data_dir ниже).
        from android.storage import app_storage_path  # type: ignore
        return Path(app_storage_path())
    # Windows -> %LOCALAPPDATA%\Marsbeat, Linux -> ~/.local/share/Marsbeat, macOS -> ~/Library/Application Support/Marsbeat
    return Path(user_data_dir(APP_NAME, APP_AUTHOR))

def _writable_config_base() -> Path:
    if platform == "android":
        return _writable_base()
    return Path(user_config_dir(APP_NAME, APP_AUTHOR))

# Ленивые геттеры — важно для Android, где реальный путь известен только в App.on_start
_DATA_DIR: Path | None = None
_CONFIG_DIR: Path | None = None

def get_data_dir() -> Path:
    global _DATA_DIR
    if _DATA_DIR is None:
        _DATA_DIR = _writable_base()
        _DATA_DIR.mkdir(parents=True, exist_ok=True)
    return _DATA_DIR

def get_config_dir() -> Path:
    global _CONFIG_DIR
    if _CONFIG_DIR is None:
        _CONFIG_DIR = _writable_config_base()
        _CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    return _CONFIG_DIR

def db_path() -> Path:
    return get_data_dir() / "user_database.db"

def user_config_path() -> Path:
    return get_config_dir() / "user_config.yaml"