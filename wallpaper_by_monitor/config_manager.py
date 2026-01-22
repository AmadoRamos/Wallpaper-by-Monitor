from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional
import json
import logging

logger = logging.getLogger(__name__)


@dataclass
class AppConfig:
    mode: int = 1
    folder_landscape: Optional[str] = None
    folder_portrait: Optional[str] = None
    output_folder: Optional[str] = None
    status: str = "on"
    auto_change_enabled: bool = False
    auto_change_interval: int = 60
    auto_change_unit: str = "minutes"
    start_with_windows: bool = False
    notifications_enabled: bool = True
    notify_config: bool = True
    notify_wallpaper: bool = True
    notify_status: bool = True

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "AppConfig":
        return cls(
            mode=data.get("mode", 1),
            folder_landscape=data.get("folder_landscape"),
            folder_portrait=data.get("folder_portrait"),
            output_folder=data.get("output_folder"),
            status=data.get("status", "on"),
            auto_change_enabled=data.get("auto_change_enabled", False),
            auto_change_interval=data.get("auto_change_interval", 60),
            auto_change_unit=data.get("auto_change_unit", "minutes"),
            start_with_windows=data.get("start_with_windows", False),
            notifications_enabled=data.get("notifications_enabled", True),
            notify_config=data.get("notify_config", True),
            notify_wallpaper=data.get("notify_wallpaper", True),
            notify_status=data.get("notify_status", True)
        )


class ConfigManager:
    DEFAULT_CONFIG = AppConfig()

    def __init__(self, config_path: str | Path = "config.json") -> None:
        self.config_path = Path(config_path)
        self._config: AppConfig = self.DEFAULT_CONFIG

    def load(self) -> AppConfig:
        try:
            if self.config_path.exists():
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self._config = AppConfig.from_dict(data)
                    logger.info(f"Configuración cargada desde {self.config_path}")
            else:
                logger.warning(f"Archivo de configuración no encontrado, usando defaults")
                self._config = self.DEFAULT_CONFIG
        except json.JSONDecodeError as e:
            logger.error(f"Error al parsear config.json: {e}")
            self._config = self.DEFAULT_CONFIG
        except Exception as e:
            logger.error(f"Error inesperado al cargar configuración: {e}")
            self._config = self.DEFAULT_CONFIG

        return self._config

    def save(self, config: Optional[AppConfig] = None) -> bool:
        if config is not None:
            self._config = config

        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self._config.to_dict(), f, ensure_ascii=False, indent=4)
                logger.info(f"Configuración guardada en {self.config_path}")
                return True
        except Exception as e:
            logger.error(f"Error al guardar configuración: {e}")
            return False

    def get(self) -> AppConfig:
        return self._config

    def update(self, **kwargs) -> None:
        current_dict = self._config.to_dict()
        current_dict.update(kwargs)
        self._config = AppConfig.from_dict(current_dict)

    def reset(self) -> None:
        self._config = self.DEFAULT_CONFIG
        self.save()
        logger.info("Configuración restablecida a valores por defecto")
