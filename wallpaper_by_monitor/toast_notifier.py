import threading
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

try:
    from win11toast import toast
    TOAST_AVAILABLE = True
except ImportError:
    TOAST_AVAILABLE = False


class ToastNotifier:
    _icon_path: Optional[str] = None

    @classmethod
    def set_icon(cls, icon_path: str | Path) -> None:
        cls._icon_path = str(icon_path)

    @classmethod
    def show(
        cls,
        title: str,
        message: str,
        duration: str = "short"
    ) -> None:
        if not TOAST_AVAILABLE:
            return

        def _show_toast() -> None:
            try:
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
    def show_config_saved(cls) -> None:
        cls.show(
            "Wallpaper by Monitor",
            "Configuración guardada correctamente"
        )

    @classmethod
    def show_folder_selected(cls, folder_type: str, image_count: int) -> None:
        cls.show(
            "Wallpaper by Monitor",
            f"Carpeta {folder_type}: {image_count} imágenes cargadas"
        )

    @classmethod
    def show_wallpaper_changed(cls) -> None:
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
    def show_no_images(cls, folder_type: str) -> None:
        cls.show(
            "Wallpaper by Monitor",
            f"No se encontraron imágenes en la carpeta {folder_type}"
        )

    @classmethod
    def show_no_monitors(cls) -> None:
        cls.show(
            "Wallpaper by Monitor",
            "No se detectaron monitores conectados"
        )
