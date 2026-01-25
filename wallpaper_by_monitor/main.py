import asyncio
import logging
import os
import random
import sys
import threading
import winreg
import ctypes
from threading import Timer
from typing import Any

from customtkinter import CTk, CTkImage, CTkFrame, set_appearance_mode
from PIL import Image

from wallpaper_by_monitor.config_manager import ConfigManager, AppConfig
from wallpaper_by_monitor.constants import (
    WINDOW_GEOMETRY,
    TEMP_WALLPAPER_PATH,
    CHANGE_INTERVAL_MINUTES,
    CHANGE_INTERVAL_HOURS,
    APP_ICON_PATH,
    APP_LOGO_PATH,
    CONFIG_PATH,
    BUTTON_1_PATH,
    DEFAULT_BG_PATH,
    DEFAULT_LOGO_PATH,
    DEFAULT_WALLPAPER_PATH,
    APP_VERSION,
    LOGS_DIR
)
from wallpaper_by_monitor.logging_config import setup_logging
from wallpaper_by_monitor.utils.default_wallpaper import create_default_combined_wallpaper, create_default_wallpaper
from wallpaper_by_monitor.frames.frame_sidebar import Sidebar, SIDEBAR_WIDTH
from wallpaper_by_monitor.frames.frame_main import FrameMain
from wallpaper_by_monitor.frames.frame_config import FrameConfig
import pywinstyles
from wallpaper_by_monitor.system_tray import SystemTrayManager
from wallpaper_by_monitor.toast_notifier import ToastNotifier
from wallpaper_by_monitor.main_v2 import get_image_files_with_default, get_monitor_info, create_combined_wallpaper, set_wallpaper_style

# Configure logging
setup_logging(log_dir=LOGS_DIR, level=logging.INFO)
logger = logging.getLogger(__name__)


class App(CTk):
    def __init__(self) -> None:
        super().__init__()
        
        # Check if started minimized (e.g., from Windows startup)
        self._start_minimized = "--minimized" in sys.argv
        if self._start_minimized:
            self.withdraw()
            logger.info("Iniciando minimizado en la bandeja...")

        self.title(f"Wallpaper by Monitor v{APP_VERSION}")
        self._loop: asyncio.AbstractEventLoop | None = None
        self._system_tray: SystemTrayManager | None = None
        self._timer: Timer | None = None
        self._time_remaining: int = 0
        self._views: dict[str, Any] = {}

        self._config_manager = ConfigManager(str(CONFIG_PATH))
        self._config: AppConfig = self._config_manager.load()

        if not DEFAULT_WALLPAPER_PATH.exists():
            try:
                if DEFAULT_BG_PATH.exists() and DEFAULT_LOGO_PATH.exists():
                    create_default_wallpaper(
                        DEFAULT_BG_PATH,
                        DEFAULT_LOGO_PATH,
                        DEFAULT_WALLPAPER_PATH
                    )
                    create_default_combined_wallpaper(
                        DEFAULT_WALLPAPER_PATH
                    )
            except Exception as e:
                logger.error(f"No se pudo generar wallpaper default: {e}")

        # Set AppUserModelID to ensure the taskbar icon is correctly displayed
        try:
            myappid = 'amadoramos.wallpaper.monitor.v1'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except Exception:
            pass

        self.geometry(WINDOW_GEOMETRY)
        self._setup_ui()

        self.imagen_1 = CTkImage(
            light_image=Image.open(BUTTON_1_PATH),
            dark_image=Image.open(BUTTON_1_PATH),
            size=(250, 250)
        )

        # Apply Modern Windows 11 Styling
        self._apply_modern_effects()
        
        # Set Window Icon
        try:
            self.iconbitmap(str(APP_ICON_PATH))
        except Exception as e:
            logger.error(f"Error setting window icon: {e}")

        self._setup_system_tray()
        self._setup_async()

        self.protocol('WM_DELETE_WINDOW', self._minimize_to_tray)

        if self._config.auto_change_enabled:
            self._start_auto_change()

        # Check if started minimized (e.g., from Windows startup)
        if self._start_minimized:
            self.after(10, self._minimize_to_tray)

    def _setup_ui(self) -> None:
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=1)

        self.sidebar = Sidebar(self, on_nav=self._switch_view)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)

        self.divider = CTkFrame(self, width=2, fg_color="gray35")
        self.divider.grid(row=0, column=1, sticky="ns")

        self.content_frame = CTkFrame(self, fg_color="transparent", corner_radius=0)
        self.content_frame.grid(row=0, column=2, sticky="nsew", padx=0, pady=0)
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        self._views = {
            'main': FrameMain(self.content_frame, on_change=self._change_wallpaper),
            'config': FrameConfig(self.content_frame, on_change=self._change_wallpaper)
        }

        self._views['main'].grid(row=0, column=0, sticky="nsew")
        self._views['config'].grid(row=0, column=0, sticky="nsew")

        self._views['config'].set_config(self._config_manager, self._config)
        self._views['main'].lift()

    def _apply_modern_effects(self) -> None:
        """Applies Mica/Acrylic effects to the window."""
        try:
            # Set application to dark mode (required for Mica to look best)
            set_appearance_mode("Dark")
            
            # Apply Mica effect
            pywinstyles.apply_style(self, "mica")
            
            logger.info("Efectos Mica aplicados correctamente")
        except Exception as e:
            logger.error(f"Error al aplicar efectos modernos: {e}")

    def _switch_view(self, view_id: str) -> None:
        for view in self._views.values():
            view.grid_remove()

        self._views[view_id].grid(row=0, column=0, sticky="nsew")
        self._views[view_id].lift()

        if view_id == 'main':
            self._views[view_id].refresh()

    def _setup_system_tray(self) -> None:
        ToastNotifier.set_icon(str(APP_LOGO_PATH))

    def _setup_async(self) -> None:
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)

    def _minimize_to_tray(self) -> None:
        self.withdraw()
        self._system_tray = SystemTrayManager(
            self,
            on_show=self._show_window,
            on_change_wallpaper=self._change_wallpaper,
            on_quit=self._quit
        )
        self._system_tray.run()
        logger.info("Ventana minimizada a la bandeja")

    def _show_window(self) -> None:
        self.deiconify()
        self.focus_force()
        self.lift()
        logger.info("Ventana restaurada")

    def _quit(self) -> None:
        if self._system_tray:
            self._system_tray.stop()
            self._system_tray = None
        if self._loop:
            try:
                self._loop.stop()
            except Exception:
                pass
            self._loop = None
        if self._timer:
            self._timer.cancel()
            self._timer = None
        self.destroy()

    def _change_wallpaper(self) -> None:
        logger.info("Cambiando wallpaper...")
        success = self._update_wallpaper()

        if 'main' in self._views:
            self._views['main'].on_change_complete(success)

    def _update_wallpaper(self) -> bool:
        try:
            images_by_monitor: dict[int, str] = {}

            images = get_image_files_with_default(self._config.folder_portrait)
            if images:
                images_by_monitor[1] = random.choice(images)

            images = get_image_files_with_default(self._config.folder_landscape)
            if images:
                images_by_monitor[0] = random.choice(images)

            if not images_by_monitor:
                logger.warning("No hay imágenes configuradas")
                ToastNotifier.show_no_images("ambos", self._config)
                return False

            monitor_info = get_monitor_info()
            if not monitor_info:
                logger.error("No se detectaron monitores")
                ToastNotifier.show_no_monitors(self._config)
                return False

            create_combined_wallpaper(
                monitor_info,
                images_by_monitor,
                self._config.mode,
                self._config.output_folder
            )
            set_wallpaper_style("span")

            logger.info("Wallpaper actualizado correctamente")
            ToastNotifier.show_wallpaper_changed(self._config)

            if 'main' in self._views:
                self._views['main'].update_wallpaper()

            return True

        except Exception as e:
            logger.exception(f"Error al actualizar wallpaper: {e}")
            ToastNotifier.show_error("Error al cambiar wallpaper")
            return False

    def _get_interval_seconds(self) -> int:
        if self._config.auto_change_unit == "hours":
            return self._config.auto_change_interval * 3600
        return self._config.auto_change_interval * 60

    def _start_auto_change(self) -> None:
        self._stop_auto_change()
        interval = self._get_interval_seconds()
        if interval > 0:
            self._timer = Timer(interval, self._on_auto_change_tick)
            self._timer.start()
            logger.info(f"Timer de cambio automático iniciado ({interval} segundos)")
            self._update_status_display()

    def _stop_auto_change(self) -> None:
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None
            logger.info("Timer de cambio automático detenido")

    def _on_auto_change_tick(self) -> None:
        self._timer = None
        self._update_wallpaper()
        self._start_auto_change()

    def _update_status_display(self) -> None:
        if self._config.auto_change_enabled:
            interval = self._get_interval_seconds()
            if interval >= 3600:
                hours = interval // 3600
                mins = (interval % 3600) // 60
                text = f"Activo - Próximo: {hours}h {mins}m"
            elif interval >= 60:
                mins = interval // 60
                text = f"Activo - Próximo: {mins} min"
            else:
                text = f"Activo - Próximo: {interval} s"
        else:
            text = "Inactivo"

        if 'config' in self._views:
            self._views['config'].update_status(text)

        if self._system_tray:
            self._system_tray.update_auto_change_status(
                self._config.auto_change_enabled,
                self._get_interval_seconds() if self._config.auto_change_enabled else 0
            )


if __name__ == "__main__":
    app = App()
    app.mainloop()
