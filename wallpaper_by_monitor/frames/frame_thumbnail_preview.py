import os
import sys
from collections import deque
from typing import Any, Optional
from tkinter import messagebox
from customtkinter import CTkFrame, CTkLabel, CTkImage
from PIL import Image
import logging

from ..constants import LOAD_IMAGE_SIZE, IMAGE_EXTENSIONS
from ..thumbnail_cache import thumbnail_cache

logger = logging.getLogger(__name__)

_MAX_LOADED_IMAGES = 20


class ThumbnailPreview(CTkFrame):
    def __init__(
        self,
        master: Any,
        max_thumbnails: int = 3,
        thumbnail_size: tuple[int, int] = (80, 80)
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._max_thumbnails = max_thumbnails
        self._thumbnail_size = thumbnail_size
        self._labels: list[CTkLabel] = []
        self._loaded_images: deque = deque(maxlen=_MAX_LOADED_IMAGES)
        self._current_folder: Optional[str] = None
        self._setup_ui()

    def _setup_ui(self) -> None:
        self.grid_columnconfigure(tuple(range(self._max_thumbnails)), weight=0, uniform="thumb")
        self.grid_rowconfigure(0, weight=1)

        for i in range(self._max_thumbnails):
            label = CTkLabel(
                self,
                text="",
                font=("Arial", 10),
                text_color="gray50",
                cursor="hand2"
            )
            label.grid(row=0, column=i, padx=5, pady=5)
            label.bind("<Button-1>", lambda e: self._on_click())
            self._labels.append(label)

        self.bind("<Button-1>", lambda e: self._on_click())
        self.configure(cursor="hand2")

    def _on_click(self) -> None:
        if self._current_folder and os.path.isdir(self._current_folder):
            confirmed = messagebox.askyesno(
                "Abrir carpeta",
                f"¿Deseas abrir la carpeta?\n\n{self._current_folder}"
            )

            if not confirmed:
                return

            self.configure(cursor="watch")
            self.update_idletasks()

            try:
                os.startfile(self._current_folder)
                logger.info(f"Carpeta abierta: {self._current_folder}")
            except Exception as e:
                messagebox.showerror(
                    "Error",
                    f"No se pudo abrir la carpeta:\n{e}"
                )
            finally:
                self.configure(cursor="hand2")

    def _load_image(self, image_path: str) -> Optional[Image.Image]:
        return thumbnail_cache.get_thumbnail(image_path, self._thumbnail_size)

    def set_folder(self, folder_path: str) -> None:
        self._current_folder = folder_path
        
        # Keep old references alive until we finish setting new ones
        # This prevents TclError if Tkinter tries to paint while we are in transition
        _old_refs = list(self._loaded_images)
        
        self.clear()
        self.update_idletasks() # Force labels to process 'None' image

        if not folder_path or not os.path.isdir(folder_path):
            return

        image_files = sorted([
            f for f in os.listdir(folder_path)
            if os.path.splitext(f)[1].lower() in IMAGE_EXTENSIONS
        ])

        if not image_files:
            for label in self._labels:
                label.configure(text="Sin imágenes", image=None)
            return

        selected_files = image_files[:self._max_thumbnails]

        for i, filename in enumerate(selected_files):
            if i >= len(self._labels):
                break

            image_path = os.path.join(folder_path, filename)
            img = self._load_image(image_path)

            if img:
                ctk_img = CTkImage(
                    light_image=img,
                    dark_image=img,
                    size=img.size
                )
                self._loaded_images.append((ctk_img, img))
                label = self._labels[i]
                label.configure(image=ctk_img, text="")
                label.image = ctk_img # Explicit reference to prevent deletion
            else:
                self._labels[i].configure(text="Error", image=None)

        for label in self._labels[len(selected_files):]:
            label.configure(text="", image=None)
        
        self.update_idletasks()
        # _old_refs will be cleaned up here as it goes out of scope safely

    def clear(self) -> None:
        for label in self._labels:
            try:
                label.configure(image=None, text="")
                if hasattr(label, 'image'):
                    label.image = None
            except Exception:
                pass
        self._loaded_images.clear()
