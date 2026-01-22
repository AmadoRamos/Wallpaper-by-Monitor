import os
import sys
from typing import Any, Callable
from PIL import Image
from customtkinter import CTkFrame, CTkButton, CTkLabel, CTkImage, CTkProgressBar

from ..constants import (
    BUTTON_COLOR,
    BUTTON_SELECT_FOLDER,
    FOLDER_ICON_PATH,
    FOLDER_ICON_W_PATH,
    FOLDER_ICON_SIZE
)


class FrameFolder(CTkFrame):
    def __init__(
        self,
        master: Any,
        title: str,
        callback: Callable[[], None]
    ) -> None:
        super().__init__(master)
        self._callback = callback
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)

        icon_image = CTkImage(
            light_image=Image.open(FOLDER_ICON_PATH),
            dark_image=Image.open(FOLDER_ICON_W_PATH),
            size=FOLDER_ICON_SIZE
        )
        self.icon_label = CTkLabel(self, image=icon_image, text="")
        self.title_label = CTkLabel(self, text=title, corner_radius=6, anchor='e')
        self.button = CTkButton(
            self,
            text=BUTTON_SELECT_FOLDER,
            width=150,
            height=40,
            fg_color=BUTTON_COLOR,
            command=callback
        )
        self.progress_bar = CTkProgressBar(
            self,
            orientation="horizontal",
            mode="determinate",
            progress_color="#4CAF50"
        )

        self.icon_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.title_label.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        self.button.grid(row=0, column=3, padx=10, pady=0, sticky="w")
        self.progress_bar.grid(
            row=1, column=0, columnspan=4, padx=10, pady=(5, 0), sticky="ew"
        )
        self.progress_bar.set(0)
        self.progress_bar.stop()

    def start_progress(self, total: int) -> None:
        if total > 0:
            self.progress_bar.set(0)
            self.progress_bar.start()
        else:
            self.stop_progress()

    def update_progress(self, current: int, total: int) -> None:
        if total > 0:
            progress = min(current / total, 1.0)
            self.progress_bar.set(progress)

    def stop_progress(self) -> None:
        self.progress_bar.stop()
        self.progress_bar.set(0)
