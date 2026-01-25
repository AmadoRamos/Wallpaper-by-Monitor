import os
import sys
from typing import Callable, Any
from customtkinter import CTkFrame, CTkButton, CTkLabel, CTkImage

from ..constants import (
    BUTTON_COLOR,
    BUTTON_SELECTED_COLOR,
    FOLDER_ICON_PATH,
    FOLDER_ICON_W_PATH,
    FOLDER_ICON_SIZE,
    APP_LOGO_PATH,
    APP_VERSION
)
from PIL import Image


SIDEBAR_WIDTH = 220


class Sidebar(CTkFrame):
    def __init__(
        self,
        master: Any,
        on_nav: Callable[[str], None]
    ) -> None:
        super().__init__(master, width=SIDEBAR_WIDTH, corner_radius=0, fg_color="transparent")
        self._on_nav = on_nav
        self._current_view = "main"
        self._buttons = {}

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=0)
        self.grid_rowconfigure(4, weight=0)
        self.grid_columnconfigure(0, weight=1)

        self._setup_header()
        self._setup_nav_buttons()
        
        # Initial state for "main" button
        self._update_button_styles("main")

    def _setup_header(self) -> None:
        logo_image = Image.open(APP_LOGO_PATH).convert("RGBA")
        self.icon_image = CTkImage(
            light_image=logo_image,
            dark_image=logo_image,
            size=(32, 32)
        )

        header_frame = CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=10, pady=(20, 10), sticky="ew")

        icon_label = CTkLabel(header_frame, image=self.icon_image, text="", fg_color="transparent")
        icon_label.pack(side="left", padx=(0, 10))

        title_label = CTkLabel(
            header_frame,
            text="Wallpaper\nby Monitor",
            font=("Arial", 16, "bold"),
            justify="left"
        )
        title_label.pack(side="left")

        version_label = CTkLabel(
            self,
            text=f"v{APP_VERSION}",
            font=("Arial", 10),
            text_color="gray50"
        )
        version_label.grid(row=1, column=0, pady=(0, 10))

    def _setup_nav_buttons(self) -> None:
        nav_items = [
            ("main", "Dashboard", "Vista principal y control"),
            ("config", "Configuración", "Carpetas y automatización"),
        ]

        for i, (view_id, text, tooltip) in enumerate(nav_items, start=2):
            btn = CTkButton(
                self,
                text=text,
                font=("Segoe UI", 13, "bold" if view_id == "main" else "normal"),
                height=40,
                fg_color="transparent",
                hover_color="gray25",
                anchor="w",
                corner_radius=6,
                command=lambda v=view_id: self._on_click(v)
            )
            btn.grid(row=i, column=0, padx=12, pady=2, sticky="ew")
            self._buttons[view_id] = btn

    def _on_click(self, view_id: str) -> None:
        if view_id == self._current_view:
            return

        self._update_button_styles(view_id)
        self._current_view = view_id
        self._on_nav(view_id)

    def _update_button_styles(self, active_view: str) -> None:
        for view_id, btn in self._buttons.items():
            if view_id == active_view:
                btn.configure(
                    fg_color="gray25",
                    font=("Segoe UI", 13, "bold"),
                    border_width=0
                )
                # Note: CTkButton doesn't support border_color with transparent fg_color efficiently
                # for side accents, but we can use this style for now.
            else:
                btn.configure(
                    fg_color="transparent",
                    font=("Segoe UI", 13, "normal")
                )

    @property
    def current_view(self) -> str:
        return self._current_view
