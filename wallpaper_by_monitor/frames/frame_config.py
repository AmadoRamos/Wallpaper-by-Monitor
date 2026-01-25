import os
import sys
from datetime import datetime, timedelta
from typing import Callable, Any
from tkinter import filedialog, messagebox
from customtkinter import CTkScrollableFrame, CTkFrame, CTkLabel, CTkButton, CTkSwitch, CTkEntry, CTkComboBox, CTkImage
from PIL import Image

from ..constants import (
    BUTTON_COLOR,
    BUTTON_1_PATH,
    BUTTON_2_PATH,
    FG_COLOR_GREEN,
    FG_COLOR_GRAY30,
    PORTRAIT_THUMBNAIL_SIZE,
    LANDSCAPE_THUMBNAIL_SIZE,
    TITLE_PORTRAIT,
    TITLE_LANDSCAPE,
    CHANGE_INTERVAL_MINUTES,
    CHANGE_INTERVAL_HOURS,
    MIN_CHANGE_INTERVAL_MINUTES,
    MAX_CHANGE_INTERVAL_HOURS,
    FOLDER_TYPE_PORTRAIT,
    FOLDER_TYPE_LANDSCAPE,
    FOLDER_TYPE_PORTRAIT_KEYWORD,
    MODE_LEFT,
    MODE_RIGHT,
)

from ..utils.startup import is_startup_enabled, set_startup
from .frame_thumbnail_preview import ThumbnailPreview


SECTION_HEADER_BG = "gray25"
SECTION_HEADER_TEXT = "white"
SECTION_PADDING = 12


def _create_section_header(parent: Any, text: str) -> CTkFrame:
    header_frame = CTkFrame(parent, fg_color="transparent")
    header_frame.grid_columnconfigure(0, weight=1)

    CTkLabel(
        header_frame,
        text=text,
        font=("Segoe UI", 16, "bold"),
        text_color="white"
    ).grid(row=0, column=0, padx=0, pady=(10, 5), sticky="w")
    return header_frame


def _create_config_row(parent: Any, row: int) -> CTkFrame:
    """Creates a row frame with hover effect."""
    row_frame = CTkFrame(parent, fg_color="transparent", corner_radius=6)
    row_frame.grid(row=row, column=0, columnspan=2, sticky="ew", padx=4, pady=2)
    row_frame.grid_columnconfigure(0, weight=1)

    def on_enter(e):
        row_frame.configure(fg_color="gray20")

    def on_leave(e):
        row_frame.configure(fg_color="transparent")

    row_frame.bind("<Enter>", on_enter)
    row_frame.bind("<Leave>", on_leave)

    return row_frame


class FrameConfig(CTkScrollableFrame):
    def __init__(
        self,
        master: Any,
        on_change: Callable[[], None],
        **kwargs: Any
    ) -> None:
        super().__init__(master, fg_color="transparent", **kwargs)
        self._on_change = on_change
        self._config = None
        self._config_manager = None
        self._last_save_time: datetime = datetime.min

        self.grid_columnconfigure(0, weight=1)

        self._setup_header()
        self._setup_folders_section()
        self._setup_position_section()
        self._setup_output_folder_section()
        self._setup_auto_section()
        self._setup_notifications_section()

    def _setup_header(self) -> None:
        self.title_label = CTkLabel(
            self,
            text="Configuración",
            font=("Segoe UI", 28, "bold")
        )
        self.title_label.grid(row=0, column=0, padx=30, pady=(30, 5), sticky="w")

        self.subtitle_label = CTkLabel(
            self,
            text="Personaliza el comportamiento de tus fondos de pantalla",
            font=("Segoe UI", 14),
            text_color="gray60"
        )
        self.subtitle_label.grid(row=1, column=0, padx=30, pady=(0, 20), sticky="w")

    def _setup_folders_section(self) -> None:
        section_container = CTkFrame(self, fg_color="transparent")
        section_container.grid(row=2, column=0, padx=30, pady=(10, 0), sticky="ew")
        section_container.grid_columnconfigure(0, weight=1)

        header = _create_section_header(section_container, "Carpetas de Imágenes")
        header.grid(row=0, column=0, pady=(0, 10), sticky="ew")

        folder_frame = CTkFrame(section_container, fg_color="transparent")
        folder_frame.grid(row=1, column=0, sticky="ew")
        folder_frame.grid_columnconfigure(0, weight=1)
        folder_frame.grid_columnconfigure(1, weight=1)

        self._portrait_frame = self._create_folder_selector(
            folder_frame,
            "Pantalla Ultrawide (Portrait)",
            TITLE_PORTRAIT,
            0,
            0,
            PORTRAIT_THUMBNAIL_SIZE
        )

        self._landscape_frame = self._create_folder_selector(
            folder_frame,
            "Pantalla Normal (Landscape)",
            TITLE_LANDSCAPE,
            1,
            0,
            LANDSCAPE_THUMBNAIL_SIZE
        )

    def _setup_position_section(self) -> None:
        section_container = CTkFrame(self, fg_color="transparent")
        section_container.grid(row=3, column=0, padx=30, pady=(20, 0), sticky="ew")
        section_container.grid_columnconfigure(0, weight=1)

        header = _create_section_header(section_container, "Posición Pantalla Ultrawide")
        header.grid(row=0, column=0, pady=(0, 10), sticky="ew")

        position_frame = CTkFrame(section_container, fg_color="gray12", border_width=1, border_color="gray25", corner_radius=8)
        position_frame.grid(row=1, column=0, sticky="ew")
        position_frame.grid_columnconfigure(0, weight=1)
        position_frame.grid_columnconfigure(1, weight=1)

        CTkLabel(
            position_frame,
            text="¿En qué lado está la pantalla ultrawide?",
            font=("Segoe UI", 13)
        ).grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 10), sticky="w")

        left_image = CTkImage(
            light_image=Image.open(BUTTON_1_PATH),
            dark_image=Image.open(BUTTON_1_PATH),
            size=(200, 150)
        )
        self._left_button = CTkButton(
            position_frame,
            image=left_image,
            text="",
            width=200,
            height=150,
            fg_color="gray30",
            hover_color="gray35",
            command=lambda: self._on_position_changed(MODE_LEFT)
        )
        self._left_button.grid(row=1, column=0, padx=15, pady=10)

        right_image = CTkImage(
            light_image=Image.open(BUTTON_2_PATH),
            dark_image=Image.open(BUTTON_2_PATH),
            size=(200, 150)
        )
        self._right_button = CTkButton(
            position_frame,
            image=right_image,
            text="",
            width=200,
            height=150,
            fg_color="gray30",
            hover_color="gray35",
            command=lambda: self._on_position_changed(MODE_RIGHT)
        )
        self._right_button.grid(row=1, column=1, padx=15, pady=10)

        self._position_label = CTkLabel(
            position_frame,
            text="",
            font=("Segoe UI", 12),
            text_color="gray60"
        )
        self._position_label.grid(row=2, column=0, columnspan=2, padx=15, pady=(5, 15), sticky="w")

    def _on_position_changed(self, mode: int) -> None:
        if self._config:
            self._config.mode = mode
            self._config_manager.save(self._config)
            self._update_position_buttons()
            self._on_change()

    def _update_position_buttons(self) -> None:
        if not self._config:
            return

        current_mode = self._config.mode
        left_color = "#0067c0" if current_mode == MODE_LEFT else "gray30"
        right_color = "#0067c0" if current_mode == MODE_RIGHT else "gray30"

        self._left_button.configure(fg_color=left_color)
        self._right_button.configure(fg_color=right_color)

        position_text = "Izquierda" if current_mode == MODE_LEFT else "Derecha"
        self._position_label.configure(text=f"Posición actual: {position_text}")

    def _setup_output_folder_section(self) -> None:
        section_container = CTkFrame(self, fg_color="transparent")
        section_container.grid(row=4, column=0, padx=30, pady=(20, 0), sticky="ew")
        section_container.grid_columnconfigure(0, weight=1)

        header = _create_section_header(section_container, "Carpeta de Salida")
        header.grid(row=0, column=0, pady=(0, 10), sticky="ew")

        output_frame = CTkFrame(section_container, fg_color="gray12", border_width=1, border_color="gray25", corner_radius=8)
        output_frame.grid(row=1, column=0, sticky="ew")
        output_frame.grid_columnconfigure(0, weight=1)

        CTkLabel(
            output_frame,
            text="Carpeta donde se guardarán los wallpapers generados",
            font=("Segoe UI", 13)
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        self._output_path_label = CTkLabel(
            output_frame,
            text="Usando carpeta del proyecto",
            font=("Segoe UI", 11),
            text_color="gray50"
        )
        self._output_path_label.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="w")

        btn = CTkButton(
            output_frame,
            text="Cambiar Carpeta de Salida",
            font=("Segoe UI", 12),
            height=32,
            fg_color="gray25",
            hover_color="gray35",
            command=self._on_select_output_folder
        )
        btn.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="ew")

    def _on_select_output_folder(self) -> None:
        from ..toast_notifier import ToastNotifier

        folder_path = filedialog.askdirectory(title="Seleccionar Carpeta de Salida")
        if not folder_path:
            return

        self._output_path_label.configure(text=folder_path)

        if self._config:
            self._config.output_folder = folder_path
            self._config_manager.save(self._config)
            from ..toast_notifier import ToastNotifier
            ToastNotifier.show_config_saved(self._config)
            self._on_change()

    def _create_folder_selector(
        self,
        parent: Any,
        title: str,
        btn_text: str,
        col: int,
        row: int,
        thumbnail_size: tuple[int, int]
    ) -> dict:
        frame = CTkFrame(parent, fg_color="gray12", border_width=1, border_color="gray25", corner_radius=8)
        frame.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        CTkLabel(
            frame,
            text=title,
            font=("Segoe UI", 13, "bold")
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        path_label = CTkLabel(
            frame,
            text="No seleccionada",
            font=("Segoe UI", 11),
            text_color="gray50",
            wraplength=250
        )
        path_label.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="w")

        thumbnail_preview = ThumbnailPreview(frame, max_thumbnails=3, thumbnail_size=(75, 75))
        thumbnail_preview.grid(row=3, column=0, padx=15, pady=(0, 15), sticky="ew")

        folder_type = FOLDER_TYPE_PORTRAIT if FOLDER_TYPE_PORTRAIT_KEYWORD in title else FOLDER_TYPE_LANDSCAPE
        btn = CTkButton(
            frame,
            text=btn_text,
            font=("Segoe UI", 12),
            height=32,
            fg_color="gray25",
            hover_color="gray35",
            command=lambda ft=folder_type, pl=path_label, tp=thumbnail_preview: self._on_select_folder(ft, pl, tp)
        )
        btn.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="ew")

        return {"frame": frame, "path_label": path_label, "button": btn, "thumbnail": thumbnail_preview}

    def _on_select_folder(self, folder_type: str, path_label: CTkLabel, thumbnail_preview: ThumbnailPreview) -> None:
        folder_path = filedialog.askdirectory(title=f"Seleccionar carpeta {folder_type}")
        if not folder_path:
            return

        path_label.configure(text=folder_path[:45] + "..." if len(folder_path) > 45 else folder_path)
        thumbnail_preview.set_folder(folder_path)

        if self._config_manager:
            if folder_type == "portrait":
                self._config.folder_portrait = folder_path
            else:
                self._config.folder_landscape = folder_path
            self._config_manager.save(self._config)

        self._on_change()

    def _setup_auto_section(self) -> None:
        section_container = CTkFrame(self, fg_color="transparent")
        section_container.grid(row=5, column=0, padx=30, pady=(20, 0), sticky="ew")
        section_container.grid_columnconfigure(0, weight=1)

        header = _create_section_header(section_container, "Cambio Automático")
        header.grid(row=0, column=0, pady=(0, 10), sticky="ew")

        auto_frame = CTkFrame(section_container, fg_color="gray12", border_width=1, border_color="gray25", corner_radius=8)
        auto_frame.grid(row=1, column=0, sticky="ew")
        auto_frame.grid_columnconfigure(0, weight=1)

        # Row 1: Activar cambio automático
        row1 = _create_config_row(auto_frame, 0)
        CTkLabel(
            row1,
            text="Activar cambio automático",
            font=("Segoe UI", 13)
        ).grid(row=0, column=0, padx=15, pady=(15, 8), sticky="w")

        self._auto_switch = CTkSwitch(
            row1,
            text="",
            progress_color="#0067c0",
            command=self._on_auto_toggle
        )
        self._auto_switch.grid(row=0, column=1, padx=15, pady=(15, 10), sticky="e")

        # Row 2: Intervalo entre cambios
        row2 = _create_config_row(auto_frame, 1)
        CTkLabel(
            row2,
            text="Intervalo entre cambios",
            font=("Segoe UI", 13)
        ).grid(row=0, column=0, padx=15, pady=(15, 8), sticky="w")

        interval_frame = CTkFrame(row2, fg_color="transparent")
        interval_frame.grid(row=0, column=1, padx=15, pady=5, sticky="e")

        self._interval_entry = CTkEntry(interval_frame, width=60, font=("Segoe UI", 12))
        self._interval_entry.insert(0, "60")
        self._interval_entry.grid(row=0, column=0, padx=(0, 5), pady=5)
        self._interval_entry.bind("<KeyRelease>", lambda e: self._on_interval_changed())

        self._unit_combo = CTkComboBox(
            interval_frame,
            values=["minutos", "horas"],
            state="readonly",
            font=("Segoe UI", 12),
            dropdown_font=("Segoe UI", 12),
            command=self._on_unit_changed
        )
        self._unit_combo.set("minutos")
        self._unit_combo.grid(row=0, column=1, padx=(5, 0), pady=5)

        # Row 3: Iniciar con Windows
        row3 = _create_config_row(auto_frame, 2)
        CTkLabel(
            row3,
            text="Iniciar con Windows",
            font=("Segoe UI", 13)
        ).grid(row=0, column=0, padx=15, pady=(15, 8), sticky="w")

        self._startup_switch = CTkSwitch(
            row3,
            text="",
            progress_color="#0067c0",
            command=self._on_startup_toggle
        )
        self._startup_switch.grid(row=0, column=1, padx=15, pady=(15, 10), sticky="e")

        # Row 4: Status Label
        self._status_label = CTkLabel(
            auto_frame,
            text="Estado: Inactivo",
            font=("Segoe UI", 11),
            text_color="gray60"
        )
        self._status_label.grid(row=3, column=0, columnspan=2, padx=15, pady=(5, 15), sticky="w")

    def _on_auto_toggle(self) -> None:
        now = datetime.now()
        if now - self._last_save_time < timedelta(milliseconds=500):
            return
        self._last_save_time = now

        enabled = bool(self._auto_switch.get())
        if self._config:
            self._config.auto_change_enabled = enabled
            self._config_manager.save(self._config)
        self._update_status()

    def _validate_interval(self, interval: int, unit: str) -> tuple[bool, int]:
        if unit == "minutes":
            min_val = MIN_CHANGE_INTERVAL_MINUTES
            unit_name = "minuto(s)"
        else:
            min_val = 1
            unit_name = "hora(s)"

        if interval < min_val:
            messagebox.showerror(
                "Valor inválido",
                f"El valor mínimo permitido es {min_val} {unit_name}.\nSe ajustará automáticamente."
            )
            return False, min_val

        return True, interval

    def _on_interval_changed(self) -> None:
        try:
            interval = int(self._interval_entry.get())
            unit = "hours" if self._unit_combo.get() == "horas" else "minutes"

            is_valid, corrected_interval = self._validate_interval(interval, unit)

            if not is_valid:
                self._interval_entry.delete(0, "end")
                self._interval_entry.insert(0, str(corrected_interval))
                interval = corrected_interval

            if self._config:
                self._config.auto_change_interval = interval
                self._config.auto_change_unit = unit
                self._config_manager.save(self._config)
        except ValueError:
            pass

    def _on_unit_changed(self, value: str) -> None:
        self._on_interval_changed()

    def _on_startup_toggle(self) -> None:
        enabled = bool(self._startup_switch.get())
        if set_startup(enabled):
            if self._config:
                self._config.start_with_windows = enabled
                self._config_manager.save(self._config)

    def _update_status(self) -> None:
        if self._config and self._config.auto_change_enabled:
            interval = self._config.auto_change_interval
            unit = self._config.auto_change_unit
            if unit == "hours":
                text = f"Activo - Próximo cambio cada {interval} hora(s)"
            else:
                text = f"Activo - Próximo cambio cada {interval} minuto(s)"
        else:
            text = "Estado: Inactivo"
        self._status_label.configure(text=text)

    def set_config(self, config_manager, config: Any) -> None:
        self._config_manager = config_manager
        self._config = config

        self._auto_switch.select() if config.auto_change_enabled else self._auto_switch.deselect()
        self._startup_switch.select() if config.start_with_windows else self._startup_switch.deselect()

        self._interval_entry.delete(0, "end")
        self._interval_entry.insert(0, str(config.auto_change_interval))
        self._unit_combo.set("horas" if config.auto_change_unit == "hours" else "minutos")

        if config.folder_portrait:
            path = config.folder_portrait
            self._portrait_frame["path_label"].configure(
                text=path[:45] + "..." if len(path) > 45 else path
            )
            self._portrait_frame["thumbnail"].set_folder(path)

        if config.folder_landscape:
            path = config.folder_landscape
            self._landscape_frame["path_label"].configure(
                text=path[:45] + "..." if len(path) > 45 else path
            )
            self._landscape_frame["thumbnail"].set_folder(path)

        if config.output_folder:
            self._output_path_label.configure(text=config.output_folder)
        else:
            self._output_path_label.configure(text="Usando carpeta del proyecto")

        self._update_position_buttons()
        self._update_status()
        self._master_notify_switch.select() if config.notifications_enabled else self._master_notify_switch.deselect()
        self._update_notification_switches()

    def update_status(self, text: str) -> None:
        self._status_label.configure(text=text)

    def _setup_notifications_section(self) -> None:
        section_container = CTkFrame(self, fg_color="transparent")
        section_container.grid(row=6, column=0, padx=30, pady=(20, 0), sticky="ew")
        section_container.grid_columnconfigure(0, weight=1)

        header = _create_section_header(section_container, "Notificaciones")
        header.grid(row=0, column=0, pady=(0, 10), sticky="ew")

        notify_frame = CTkFrame(section_container, fg_color="gray12", border_width=1, border_color="gray25", corner_radius=8)
        notify_frame.grid(row=1, column=0, sticky="ew")
        notify_frame.grid_columnconfigure(0, weight=1)

        # Row 1: Master Toggle
        row1 = _create_config_row(notify_frame, 0)
        CTkLabel(
            row1,
            text="Activar todas las notificaciones",
            font=("Segoe UI", 13)
        ).grid(row=0, column=0, padx=15, pady=(15, 8), sticky="w")

        self._master_notify_switch = CTkSwitch(
            row1,
            text="",
            progress_color="#0067c0",
            command=self._on_master_notify_toggle
        )
        self._master_notify_switch.grid(row=0, column=1, padx=15, pady=(15, 10), sticky="e")

        # Row 2: Config Notify
        row2 = _create_config_row(notify_frame, 1)
        CTkLabel(
            row2,
            text="Notificaciones de configuración y carpetas",
            font=("Segoe UI", 12)
        ).grid(row=0, column=0, padx=(30, 15), pady=(5, 5), sticky="w")

        self._config_notify_switch = CTkSwitch(
            row2,
            text="",
            progress_color="#0067c0",
            command=lambda: self._on_notify_toggle("config")
        )
        self._config_notify_switch.grid(row=0, column=1, padx=15, pady=(5, 5), sticky="e")

        # Row 3: Wallpaper Notify
        row3 = _create_config_row(notify_frame, 2)
        CTkLabel(
            row3,
            text="Notificaciones de wallpaper cambiado",
            font=("Segoe UI", 12)
        ).grid(row=0, column=0, padx=(30, 15), pady=(5, 5), sticky="w")

        self._wallpaper_notify_switch = CTkSwitch(
            row3,
            text="",
            progress_color="#0067c0",
            command=lambda: self._on_notify_toggle("wallpaper")
        )
        self._wallpaper_notify_switch.grid(row=0, column=1, padx=15, pady=(5, 5), sticky="e")

        # Row 4: Status Notify
        row4 = _create_config_row(notify_frame, 3)
        CTkLabel(
            row4,
            text="Notificaciones de estado del sistema",
            font=("Segoe UI", 12)
        ).grid(row=0, column=0, padx=(30, 15), pady=(5, 15), sticky="w")

        self._status_notify_switch = CTkSwitch(
            row4,
            text="",
            progress_color="#0067c0",
            command=lambda: self._on_notify_toggle("status")
        )
        self._status_notify_switch.grid(row=0, column=1, padx=15, pady=(5, 15), sticky="e")

    def _on_master_notify_toggle(self) -> None:
        now = datetime.now()
        if now - self._last_save_time < timedelta(milliseconds=500):
            return
        self._last_save_time = now

        enabled = bool(self._master_notify_switch.get())
        if self._config:
            self._config.notifications_enabled = enabled
            # Synchronize sub-notifications with master toggle
            self._config.notify_config = enabled
            self._config.notify_wallpaper = enabled
            self._config.notify_status = enabled
            self._config_manager.save(self._config)
        self._update_notification_switches()

    def _on_notify_toggle(self, notify_type: str) -> None:
        now = datetime.now()
        if now - self._last_save_time < timedelta(milliseconds=500):
            return
        self._last_save_time = now

        if self._config:
            if notify_type == "config":
                self._config.notify_config = bool(self._config_notify_switch.get())
            elif notify_type == "wallpaper":
                self._config.notify_wallpaper = bool(self._wallpaper_notify_switch.get())
            elif notify_type == "status":
                self._config.notify_status = bool(self._status_notify_switch.get())
            self._config_manager.save(self._config)

    def _update_notification_switches(self) -> None:
        if not self._config:
            return

        master_enabled = self._config.notifications_enabled

        # Set temporary normal state to allow select/deselect to work visually
        self._config_notify_switch.configure(state="normal")
        self._wallpaper_notify_switch.configure(state="normal")
        self._status_notify_switch.configure(state="normal")

        # Update visual values
        self._config_notify_switch.select() if self._config.notify_config else self._config_notify_switch.deselect()
        self._wallpaper_notify_switch.select() if self._config.notify_wallpaper else self._wallpaper_notify_switch.deselect()
        self._status_notify_switch.select() if self._config.notify_status else self._status_notify_switch.deselect()

        # Set final state
        if not master_enabled:
            self._config_notify_switch.configure(state="disabled")
            self._wallpaper_notify_switch.configure(state="disabled")
            self._status_notify_switch.configure(state="disabled")
