import threading
import time
from typing import Callable, Optional
from PIL import Image, ImageDraw
from pystray import Icon, Menu, MenuItem
from .constants import APP_LOGO_PATH




class SystemTrayManager:
    def __init__(
        self,
        app_ref,
        on_show: Callable[[], None],
        on_change_wallpaper: Callable[[], None],
        on_quit: Callable[[], None]
    ) -> None:
        self._app_ref = app_ref
        self._on_show = on_show
        self._on_change_wallpaper = on_change_wallpaper
        self._on_quit = on_quit
        self._icon: Optional[Icon] = None
        self._thread: Optional[threading.Thread] = None
        self._running = False
        self._stopped = False
        self._auto_change_enabled = False
        self._time_remaining = 0
        self._status_text = "Cambio automático: OFF"

    def _create_menu(self) -> Menu:
        return Menu(
            MenuItem("Mostrar ventana", self._on_show_clicked, default=True),
            MenuItem("Cambiar wallpaper", self._on_change_wallpaper_clicked),
            MenuItem("───", None),
            MenuItem(
                lambda item: self._status_text,
                self._on_toggle_auto_clicked
            ),
            MenuItem("───", None),
            MenuItem("Salir", self._on_quit_clicked)
        )

    def _on_toggle_auto_clicked(self, icon: Icon, item: MenuItem) -> None:
        if self._app_ref and hasattr(self._app_ref, '_on_auto_change_toggle'):
            self._app_ref._on_auto_change_toggle(not self._auto_change_enabled)

    def update_auto_change_status(self, enabled: bool, time_remaining: int) -> None:
        self._auto_change_enabled = enabled
        self._time_remaining = time_remaining
        
        if enabled:
            if time_remaining >= 3600:
                hours = time_remaining // 3600
                mins = (time_remaining % 3600) // 60
                status_text = f"Cambio automático: ON ({hours}h {mins}m)"
            elif time_remaining >= 60:
                mins = time_remaining // 60
                status_text = f"Cambio automático: ON ({mins} min)"
            else:
                status_text = f"Cambio automático: ON ({time_remaining}s)"
        else:
            status_text = "Cambio automático: OFF"
        
        self._status_text = status_text
        if self._icon:
            self._icon.update_menu()

    def _on_show_clicked(self, icon: Icon, item: MenuItem) -> None:
        self._running = False
        if self._icon:
            try:
                self._icon.stop()
            except Exception:
                pass
        if self._on_show:
            self._app_ref.after(0, self._on_show)

    def _on_change_wallpaper_clicked(self, icon: Icon, item: MenuItem) -> None:
        if self._on_change_wallpaper:
            self._app_ref.after(0, self._on_change_wallpaper)

    def _on_quit_clicked(self, icon: Icon, item: MenuItem) -> None:
        self._running = False
        if self._on_quit:
            self._app_ref.after(0, self._on_quit)

    def run(self) -> None:
        if self._stopped:
            return

        self._running = True
        try:
            icon_image = Image.open(APP_LOGO_PATH)
        except Exception:
            # Fallback in case logo is missing
            icon_image = Image.new('RGBA', (64, 64), color=(0, 103, 192, 255))

        self._icon = Icon(
            "wallpaper_by_monitor",
            icon_image,
            "Wallpaper by Monitor",
            menu=self._create_menu()
        )
        self._thread = threading.Thread(target=self._icon.run, daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 0.5) -> None:
        if self._stopped:
            return

        self._stopped = True
        self._running = False

        if self._icon:
            try:
                self._icon.stop()
            except Exception:
                pass
            self._icon = None

        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=timeout)
            self._thread = None

    @property
    def is_running(self) -> bool:
        return self._running and not self._stopped
