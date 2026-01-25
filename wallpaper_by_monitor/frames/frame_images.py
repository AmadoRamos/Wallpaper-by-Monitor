import os
import sys
from typing import Any, Optional, Callable
from customtkinter import CTkScrollableFrame, CTkImage, CTkLabel, CTkButton
from PIL import Image
import logging

from ..constants import (
    DEFAULT_IMAGE_PATH,
    DEFAULT_IMAGE_SIZE,
    MAX_PREVIEW_IMAGES,
    BUTTON_VIEW_MORE,
    BUTTON_COLOR,
    IMAGE_EXTENSIONS
)
from ..async_image_loader import AsyncImageLoader

logger = logging.getLogger(__name__)


class FrameImages(CTkScrollableFrame):
    def __init__(self, master: Any, **kwargs: Any) -> None:
        super().__init__(master, **kwargs)
        self._labels: list[CTkLabel] = []
        self._folder_path: Optional[str] = None
        self._all_images: list[str] = []
        self._view_more_button: Optional[CTkButton] = None
        self._loader = AsyncImageLoader()
        self._loading_callbacks: dict[str, Callable] = {}
        self.grid_columnconfigure(0, weight=1)
        self.add_image(str(DEFAULT_IMAGE_PATH), DEFAULT_IMAGE_SIZE)

    def clear_frame(self) -> None:
        self._loader.cancel_pending()
        for label in self._labels:
            label.destroy()
        
        for widget in self.winfo_children():
            widget.destroy()
            
        self._labels.clear()
        self._view_more_button = None

    def load_image(
        self,
        image_path: str,
        size: tuple[int, int],
        retries: int = 1,
        delay: int = 0
    ) -> Optional[Image.Image]:
        return self._loader._blocking_load(image_path, size)

    def _create_ctk_label(
        self,
        image: Image.Image,
        size: tuple[int, int],
        column: int
    ) -> CTkLabel:
        ctk_imagen = CTkImage(
            light_image=image,
            dark_image=image,
            size=size
        )
        label = CTkLabel(self, image=ctk_imagen, text="")
        label.grid(row=1, column=column, padx=20)
        self._labels.append(label)
        return label

    def add_image(
        self,
        item: str,
        size: tuple[int, int],
        i: int = 0
    ) -> None:
        image = self._loader._blocking_load(item, size)
        if image is not None:
            self._create_ctk_label(image, size, i)

    def add_images(
        self,
        items: list[str],
        size: tuple[int, int]
    ) -> None:
        for i, item in enumerate(items):
            image = self._loader._blocking_load(item, size)
            if image is not None:
                self._create_ctk_label(image, size, i)

    def set_folder(self, folder_path: str, size: tuple[int, int]) -> None:
        self._folder_path = folder_path
        self._all_images = self._loader.get_images(folder_path)
        self.clear_frame()

        if not self._all_images:
            logger.info(f"No se encontraron imágenes en {folder_path}")
            return

        preview_count = min(len(self._all_images), MAX_PREVIEW_IMAGES)
        for i in range(preview_count):
            self.add_image(self._all_images[i], size, i)

        remaining = len(self._all_images) - MAX_PREVIEW_IMAGES
        if remaining > 0:
            self._add_view_more_button(remaining)

    async def set_folder_async(self, folder_path: str, size: tuple[int, int], on_complete: Optional[Callable[[], None]] = None) -> None:
        self._folder_path = folder_path
        self._all_images = self._loader.get_images(folder_path)
        self.clear_frame()

        if not self._all_images:
            logger.info(f"No se encontraron imágenes en {folder_path}")
            if on_complete:
                on_complete()
            return

        preview_count = min(len(self._all_images), MAX_PREVIEW_IMAGES)
        first_batch = self._all_images[:preview_count]
        remaining_count = len(self._all_images) - MAX_PREVIEW_IMAGES

        def on_image_loaded(image: Optional[Image.Image], image_path: str) -> None:
            if image is not None:
                try:
                    idx = first_batch.index(image_path)
                    self._create_ctk_label(image, size, idx)
                except ValueError:
                    pass
                except Exception:
                    pass
            # If creation was successful, the CTkImage now owns a reference.
            # However, CTkImage doesn't automatically close the PIL image.
            # We'll rely on clear_frame's explicit closure later.

        await self._loader.load_folder(
            folder_path,
            size,
            on_image_loaded=on_image_loaded,
            on_complete=lambda: self._on_images_loaded_complete(remaining_count, on_complete)
        )

    def _on_images_loaded_complete(self, remaining_count: int, on_complete: Optional[Callable[[], None]]) -> None:
        if remaining_count > 0:
            self._add_view_more_button(remaining_count)
        if on_complete:
            on_complete()

    def _add_view_more_button(self, remaining_count: int) -> None:
        button_text = f"{BUTTON_VIEW_MORE} ({remaining_count})"

        self._view_more_button = CTkButton(
            self,
            text=button_text,
            width=120,
            height=230,
            fg_color=BUTTON_COLOR,
            command=self._open_folder
        )
        self._view_more_button.grid(row=1, column=MAX_PREVIEW_IMAGES, padx=20)

    def _open_folder(self) -> None:
        """Abre la carpeta en el explorador de archivos."""
        if self._folder_path and os.path.exists(self._folder_path):
            os.startfile(self._folder_path)
            logger.info(f"Carpeta abierta: {self._folder_path}")

    def get_all_images_count(self) -> int:
        """Retorna el total de imágenes en la carpeta."""
        return len(self._all_images)

    @property
    def folder_path(self) -> Optional[str]:
        return self._folder_path


