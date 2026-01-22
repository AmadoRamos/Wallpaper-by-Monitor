import asyncio
import logging
from pathlib import Path
from typing import Callable, Optional
from PIL import Image
import os

logger = logging.getLogger(__name__)


class AsyncImageLoader:
    def __init__(self) -> None:
        self._pending_tasks: set[asyncio.Task] = set()
        self._image_extensions = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp")

    def get_images(self, folder_path: str) -> list[str]:
        images: list[str] = []
        for root_dir, _, files in os.walk(folder_path):
            for file in files:
                if file.lower().endswith(self._image_extensions):
                    images.append(os.path.join(root_dir, file))
        return images

    async def _load_image_async(
        self,
        image_path: str,
        size: tuple[int, int],
        callback: Callable[[Optional[Image.Image], str], None]
    ) -> None:
        loop = asyncio.get_event_loop()
        try:
            image = await loop.run_in_executor(
                None,
                self._blocking_load,
                image_path,
                size
            )
            callback(image, image_path)
        except Exception as e:
            logger.error(f"Error cargando imagen {image_path}: {e}")
            callback(None, image_path)

    def _blocking_load(
        self,
        image_path: str,
        size: tuple[int, int]
    ) -> Optional[Image.Image]:
        try:
            image = Image.open(image_path)
            image.thumbnail(size)
            image.load()
            return image
        except FileNotFoundError:
            logger.warning(f"Imagen no encontrada: {image_path}")
            return None
        except PermissionError:
            logger.warning(f"Sin permisos para leer: {image_path}")
            return None
        except OSError as e:
            logger.warning(f"Error de sistema leyendo imagen {image_path}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error inesperado cargando {image_path}: {e}")
            return None

    async def load_folder(
        self,
        folder_path: str,
        size: tuple[int, int],
        on_image_loaded: Callable[[Optional[Image.Image], str], None],
        on_complete: Optional[Callable[[], None]] = None
    ) -> None:
        images = self.get_images(folder_path)
        if not images:
            if on_complete:
                on_complete()
            return

        tasks = [
            self._load_image_async(img_path, size, on_image_loaded)
            for img_path in images
        ]

        await asyncio.gather(*tasks)

        if on_complete:
            on_complete()

    def cancel_pending(self) -> None:
        for task in self._pending_tasks:
            task.cancel()
        self._pending_tasks.clear()

    def get_image_count(self, folder_path: str) -> int:
        return len(self.get_images(folder_path))
