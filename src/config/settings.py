from pathlib import Path
from typing import Any
import yaml
from pydantic import BaseModel, Field

from src.config import defaults
from src.config.paths import user_config_path

class UserSettings(BaseModel):
    volume: float = Field(default=defaults.DEFAULT_VOLUME, ge=0.0, le=1.0)
    theme: str = defaults.DEFAULT_THEME
    language: str = defaults.DEFAULT_LANGUAGE
    last_track: str | None = None

class SettingsManager:
    def __init__(self, path: Path | None = None):
        self._path = path or user_config_path()
        self._model = self._load()

    def _load(self) -> UserSettings:
        if not self._path.exists():
            # Первый запуск — создаём файл с дефолтами
            model = UserSettings()
            self._save(model)
            return model
        try:
            raw: dict[str, Any] = yaml.safe_load(self._path.read_text("utf-8")) or {}
            return UserSettings(**raw)
        except Exception:
            # Битый конфиг — не падаем, откатываемся на дефолты и делаем бэкап
            backup = self._path.with_suffix(".yaml.bak")
            self._path.replace(backup)
            model = UserSettings()
            self._save(model)
            return model

    def _save(self, model: UserSettings) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(
            yaml.safe_dump(model.model_dump(), allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

    @property
    def current(self) -> UserSettings:
        return self._model

    def update(self, **kwargs) -> None:
        self._model = self._model.model_copy(update=kwargs)
        self._save(self._model)

# Синглтон-доступ из любого места
_settings: SettingsManager | None = None
def get_settings() -> SettingsManager:
    global _settings
    if _settings is None:
        _settings = SettingsManager()
    return _settings