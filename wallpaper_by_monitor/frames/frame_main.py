import os
import sys
import weakref
import logging
from typing import Any, Optional, Callable
from customtkinter import CTkFrame, CTkLabel, CTkImage, CTkButton
from PIL import Image

from ..constants import (
    TEMP_WALLPAPER_PATH,
    DEFAULT_IMAGE_PATH,
    DEFAULT_IMAGE_SIZE,
    FG_COLOR_GREEN,
    BUTTON_COLOR,
    FOLDER_ICON_PATH,
    FOLDER_ICON_W_PATH
)

logger = logging.getLogger(__name__)


SECTION_HEADER_BG = "gray35"
SECTION_HEADER_TEXT = "white"
SECTION_PADDING = 12


class FrameMain(CTkFrame):
    def __init__(self, master: Any, on_change: Callable[[], None]) -> None:
        super().__init__(master, fg_color="transparent")
        self._on_change = on_change
        self._preview_label: Optional[CTkLabel] = None
        self._loaded_image: Optional[tuple[CTkImage, Image.Image]] = None
        self._weak_ctk_image: Optional[weakref.ref] = None
        self._weak_pil_image: Optional[weakref.ref] = None
        self._last_loaded_time: float = 0

        #self._fg_color = 'gray35'

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=1)
        self.grid_rowconfigure(3, weight=0)
        self.grid_columnconfigure(0, weight=1)

        self._setup_header()
        self._setup_preview()
        self._setup_actions()

    def _setup_header(self) -> None:
        self.title_label = CTkLabel(
            self,
            text="Panel de Control",
            font=("Segoe UI", 28, "bold")
        )
        self.title_label.grid(row=0, column=0, padx=30, pady=(30, 5), sticky="w")

        self.subtitle_label = CTkLabel(
            self,
            text="Gestiona y aplica tus fondos de pantalla para cada monitor",
            font=("Segoe UI", 14),
            text_color="gray60"
        )
        self.subtitle_label.grid(row=1, column=0, padx=30, pady=(0, 20), sticky="w")

    def _setup_preview(self) -> None:
        preview_frame = CTkFrame(
            self,
            fg_color="gray12",
            border_width=1,
            border_color="gray25",
            corner_radius=12
        )
        preview_frame.grid(row=2, column=0, padx=30, pady=(20, 30), sticky="nsew")
        preview_frame.grid_rowconfigure(0, weight=1)
        preview_frame.grid_columnconfigure(0, weight=1)

        self._preview_label = CTkLabel(
            preview_frame,
            text="No hay wallpaper configurado",
            font=("Segoe UI", 14),
            text_color="gray60"
        )
        self._preview_label.grid(row=0, column=0, padx=20, pady=20)

        self._load_preview()

    def _setup_actions(self) -> None:
        action_frame = CTkFrame(self, fg_color="transparent")
        action_frame.grid(row=3, column=0, padx=30, pady=(0, 30), sticky="ew")
        action_frame.grid_columnconfigure(0, weight=1)

        self.icon_image = CTkImage(
            light_image=Image.open(FOLDER_ICON_PATH),
            dark_image=Image.open(FOLDER_ICON_W_PATH),
            size=(24, 24)
        )

        self._change_button = CTkButton(
            action_frame,
            text="Cambiar Fondos Ahora",
            font=("Segoe UI", 14, "bold"),
            height=45,
            fg_color="#0067c0",
            hover_color="#005fb8",
            corner_radius=8,
            image=self.icon_image,
            compound="right",
            command=self._on_change_pressed
        )
        self._change_button.grid(row=0, column=0, sticky="ew")

        self._status_label = CTkLabel(
            action_frame,
            text="Sistema listo",
            font=("Segoe UI", 12),
            text_color="gray60"
        )
        self._status_label.grid(row=1, column=0, pady=(8, 0))

    def _on_change_pressed(self) -> None:
        self._status_label.configure(text="Generando nuevos fondos...", text_color="#FFB900")
        self._change_button.configure(state="disabled")
        self.update_idletasks()
        self._on_change()

    def on_change_complete(self, success: bool = True) -> None:
        self._change_button.configure(state="normal")
        if success:
            self._status_label.configure(text="Fondo actualizado correctamente", text_color="#107C10")
            self._load_preview()
        else:
            self._status_label.configure(text="Error al actualizar fondo", text_color="#D13438")

    def _load_preview(self) -> None:
        if not TEMP_WALLPAPER_PATH.exists():
            self.clear_preview()
            return

        try:
            mtime = os.path.getmtime(TEMP_WALLPAPER_PATH)
            if mtime <= self._last_loaded_time and self._weak_ctk_image is not None:
                cached_ctk = self._weak_ctk_image()
                if cached_ctk is not None:
                    return

            with Image.open(TEMP_WALLPAPER_PATH) as img:
                img_copy = img.copy()

            img_copy.thumbnail((800, 400))

            ctk_img = CTkImage(
                light_image=img_copy,
                dark_image=img_copy,
                size=img_copy.size
            )

            self._weak_ctk_image = weakref.ref(ctk_img)
            self._weak_pil_image = weakref.ref(img_copy)
            self._loaded_image = (ctk_img, img_copy)
            self._last_loaded_time = mtime

            if self._preview_label:
                self._preview_label.configure(image=ctk_img, text="")
        except Exception as e:
            logger.error(f"Error cargando preview: {e}")

    def clear_preview(self) -> None:
        if self._preview_label:
            try:
                self._preview_label.configure(image=None, text="")
            except Exception as e:
                logger.debug(f"Error清理 preview: {e}")

        self._loaded_image = None
        self._weak_ctk_image = None
        self._weak_pil_image = None

    def refresh(self) -> None:
        self._load_preview()

    def update_wallpaper(self) -> None:
        self._load_preview()
