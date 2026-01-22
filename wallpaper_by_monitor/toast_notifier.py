import threading
import logging
from pathlib import Path
from typing import Optional, TYPE_CHECKING

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from wallpaper_by_monitor.config_manager import AppConfig

try:
    from win11toast import toast
    TOAST_AVAILABLE = True
except ImportError:
    toast = None
    TOAST_AVAILABLE = False


class ToastNotifier:
    _icon_path: Optional[str] = None
    _config: Optional["AppConfig"] = None

    @classmethod
    def set_icon(cls, icon_path: str | Path) -> None:
        cls._icon_path = str(icon_path)

    @classmethod
    def set_config(cls, config: "AppConfig") -> None:
        cls._config = config

    @classmethod
    def _can_show(cls, notification_type: str) -> bool:
        if not TOAST_AVAILABLE:
            return False
        if cls._config is None:
            return True
        if not cls._config.notifications_enabled:
            return False
        if notification_type == "config" and not cls._config.notify_config:
            return False
        if notification_type == "wallpaper" and not cls._config.notify_wallpaper:
            return False
        if notification_type == "status" and not cls._config.notify_status:
            return False
        return True

    @classmethod
    def show(
        cls,
        title: str,
        message: str,
        duration: str = "short"
    ) -> None:
        if not TOAST_AVAILABLE or toast is None:
            return

        def _show_toast() -> None:
            try:
                assert toast is not None
                toast(
                    title,
                    message,
                    icon=cls._icon_path,
                    duration=duration
                )
            except TypeError as e:
                if "'ValueSet' object is not callable" in str(e):
                    logger.debug("Error de compatibilidad con win11toast ignorado")
                else:
                    logger.warning(f"Error mostrando toast: {e}")
            except Exception as e:
                logger.debug(f"Error mostrando notificación: {e}")

        thread = threading.Thread(target=_show_toast, daemon=True)
        thread.start()

    @classmethod
    def show_config_saved(cls, config: "AppConfig | None" = None) -> None:
        cls._config = config
        if not cls._can_show("config"):
            return
        cls.show(
            "Wallpaper by Monitor",
            "Configuración guardada correctamente"
        )

    @classmethod
    def show_folder_selected(cls, folder_type: str, image_count: int, config: "AppConfig | None" = None) -> None:
        cls._config = config
        if not cls._can_show("config"):
            return
        cls.show(
            "Wallpaper by Monitor",
            f"Carpeta {folder_type}: {image_count} imágenes cargadas"
        )

    @classmethod
    def show_wallpaper_changed(cls, config: "AppConfig | None" = None) -> None:
        cls._config = config
        if not cls._can_show("wallpaper"):
            return
        cls.show(
            "Wallpaper by Monitor",
            "Fondo de pantalla actualizado correctamente"
        )

    @classmethod
    def show_error(cls, error_message: str) -> None:
        cls.show(
            "Wallpaper by Monitor - Error",
            error_message,
            duration="long"
        )

    @classmethod
    def show_no_images(cls, folder_type: str, config: "AppConfig | None" = None) -> None:
        cls._config = config
        if not cls._can_show("status"):
            return
        cls.show(
            "Wallpaper by Monitor",
            f"No se encontraron imágenes en la carpeta {folder_type}"
        )

    @classmethod
    def show_no_monitors(cls, config: "AppConfig | None" = None) -> None:
        cls._config = config
        if not cls._can_show("status"):
            return
        cls.show(
            "Wallpaper by Monitor",
            "No se detectaron monitores conectados"
        )
