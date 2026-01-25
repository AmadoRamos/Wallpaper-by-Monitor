
"""Configuration manager for the Wallpaper by Monitor application."""
from dataclasses import dataclass, asdict
import json
import logging
import shutil
import sys
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class AppConfig:
    """
    AppConfig manages the application's configuration settings.
    Attributes:
        mode (int): The mode of the application. Default is 1.
        folder_landscape (Optional[str]): Path to the folder containing landscape wallpapers.
        folder_portrait (Optional[str]): Path to the folder containing portrait wallpapers.
        output_folder (Optional[str]): Path to the output folder for processed wallpapers.
        status (str): The current status of the application (e.g., "on" or "off"). Default is "on".
        auto_change_enabled (bool): Whether automatic wallpaper changing is enabled. Default is False.
        auto_change_interval (int): Interval for automatic wallpaper change. Default is 60.
        auto_change_unit (str): Unit for the auto change interval (e.g., "minutes"). Default is "minutes".
        start_with_windows (bool): Whether the application starts with Windows. Default is False.
        notifications_enabled (bool): Whether notifications are enabled. Default is True.
        notify_config (bool): Whether to notify on configuration changes. Default is True.
        notify_wallpaper (bool): Whether to notify on wallpaper changes. Default is True.
        notify_status (bool): Whether to notify on status changes. Default is True.
    Methods:
        to_dict() -> dict:
            Serializes the configuration to a dictionary.
        from_dict(data: dict) -> "AppConfig":
            Creates an AppConfig instance from a dictionary.
    """
    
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
        """
        Converts the current instance into a dictionary representation.
        Returns:
            dict: A dictionary containing all the fields of the instance.
        """
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "AppConfig":
        """
        Creates an instance of AppConfig from a dictionary.
        Args:
            data (dict): A dictionary containing configuration keys and values.
        Returns:
            AppConfig: An instance of AppConfig initialized with values from the dictionary.
        """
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
    """
    ConfigManager handles loading, saving, updating, and resetting application configuration.
    Attributes:
        DEFAULT_CONFIG (AppConfig): The default configuration used when no config file is found or errors occur.
    Args:
        config_path (str | Path, optional): Path to the configuration file. Defaults to "config.json".
    Methods:
        load() -> AppConfig:
            Loads the configuration from the file if it exists, otherwise uses the default configuration.
            Returns the loaded AppConfig instance.
        save(config: Optional[AppConfig] = None) -> bool:
            Saves the current or provided configuration to the file.
            Returns True if successful, False otherwise.
        get() -> AppConfig:
            Returns the current AppConfig instance.
        update(**kwargs) -> None:
            Updates the current configuration with provided keyword arguments.
        reset() -> None:
            Resets the configuration to default values and saves it to the file.
    """
    DEFAULT_CONFIG = AppConfig()

    def __init__(self, config_path: str | Path = "config.json") -> None:
        self.config_path = Path(config_path)
        self._config: AppConfig = self.DEFAULT_CONFIG

    def load(self) -> AppConfig:
        """
        Loads the application configuration from the specified config file path.
        Attempts to read and parse the configuration file as JSON. If the file exists and is valid,
        the configuration is loaded and returned. If the file does not exist or an error occurs
        during parsing, the default configuration is used instead.
        Returns:
            AppConfig: The loaded or default application configuration.
        Raises:
            None: All exceptions are handled internally and logged.
        """
        try:
            # Migración: Si no existe en el nuevo path, buscar en el viejo
            if not self.config_path.exists():
                old_config_path = Path(sys.executable).parent / "config.json" if getattr(sys, 'frozen', False) else None
                if old_config_path and old_config_path.exists():
                    try:
                        shutil.copy2(old_config_path, self.config_path)
                        logger.info(f"Configuración migrada desde {old_config_path} a {self.config_path}")
                    except Exception as e:
                        logger.error(f"Error al migrar configuración: {e}")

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
        """
        Saves the current application configuration to a file.
        If a new configuration is provided, it replaces the current configuration before saving.
        The configuration is serialized to JSON and written to the file specified by `self.config_path`.
        Args:
            config (Optional[AppConfig]): An optional AppConfig instance to save. If not provided,
                the current configuration (`self._config`) is saved.
        Returns:
            bool: True if the configuration was saved successfully, False otherwise.
        Logs:
            - Info message on successful save.
            - Error message if an exception occurs during saving.
        """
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
        """
        Retrieve the current application configuration.
        Returns:
            AppConfig: The current application configuration instance.
        """
        return self._config

    def update(self, **kwargs) -> None:
        """
        Update the current configuration with the provided keyword arguments.
        This method updates the internal configuration by merging the given keyword arguments
        into the existing configuration. The updated configuration is then reloaded.
        Args:
            **kwargs: Arbitrary keyword arguments representing configuration fields to update.
        Returns:
            None
        """
        current_dict = self._config.to_dict()
        current_dict.update(kwargs)
        self._config = AppConfig.from_dict(current_dict)

    def reset(self) -> None:
        """
        Reset the configuration to default values.
        This method sets the current configuration to the default configuration,
        saves the updated configuration, and logs the reset action.
        """
        self._config = self.DEFAULT_CONFIG
        self.save()
        logger.info("Configuración restablecida a valores por defecto")
