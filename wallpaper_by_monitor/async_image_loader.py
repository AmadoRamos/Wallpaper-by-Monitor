"""Asynchronous Image Loader Module"""
import asyncio
import logging
from pathlib import Path
from typing import Callable, Optional
from PIL import Image
import os

logger = logging.getLogger(__name__)


class AsyncImageLoader:
    """
    AsyncImageLoader provides asynchronous loading of images from a specified folder, supporting common image formats.
    It allows for non-blocking image loading, thumbnail resizing, and callback notifications upon image load completion.
    Attributes:
        _pending_tasks (set[asyncio.Task]): Set of currently pending asyncio tasks.
        _image_extensions (tuple[str, ...]): Supported image file extensions.
    Methods:
        __init__():
            Initializes the AsyncImageLoader instance.
        get_images(folder_path: str) -> list[str]:
            Recursively retrieves all image file paths from the given folder that match supported extensions.
        async _load_image_async(
            Asynchronously loads and resizes an image, invoking the callback with the loaded image or None on failure.
        _blocking_load(
            Synchronously loads and resizes an image, handling file errors gracefully.
        async load_folder(
            Asynchronously loads all images in the specified folder, invoking callbacks for each image and upon completion.
        cancel_pending() -> None:
            Cancels all currently pending image loading tasks.
        get_image_count(folder_path: str) -> int:
            Returns the number of supported image files in the specified folder.
    """

    def __init__(self) -> None:
        self._pending_tasks: set[asyncio.Task] = set()
        self._image_extensions = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp")

    def get_images(self, folder_path: str) -> list[str]:
        """
        Recursively retrieves a list of image file paths from the specified folder.
        Args:
            folder_path (str): The path to the folder to search for image files.
        Returns:
            list[str]: A list of full file paths to images found in the folder and its subdirectories.
        """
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
        """
        Asynchronously loads an image from the specified path, resizes it to the given size, 
        and invokes the provided callback with the loaded image and image path.
        Args:
            image_path (str): The file path to the image to be loaded.
            size (tuple[int, int]): The desired size (width, height) to resize the image to.
            callback (Callable[[Optional[Image.Image], str], None]): 
                A callback function that takes the loaded PIL Image (or None if loading fails) 
                and the image path as arguments.
        Returns:
            None
        Notes:
            - The image loading and resizing is performed in a separate thread to avoid blocking the event loop.
            - If an exception occurs during loading, the callback is invoked with None as the image.
        """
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
        """
        Loads an image from the specified path, resizes it to fit within the given size, and returns the resulting Image object.
        This method handles file not found, permission, and other OS-related errors gracefully, logging appropriate warnings or errors.
        Args:
            image_path (str): The file path to the image to be loaded.
            size (tuple[int, int]): The maximum width and height for the image thumbnail.
        Returns:
            Optional[Image.Image]: The loaded and resized Image object if successful, otherwise None.
        """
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
        """
        Asynchronously loads and processes all images from a specified folder.
        Args:
            folder_path (str): The path to the folder containing images to load.
            size (tuple[int, int]): The desired size (width, height) to which each image should be resized.
            on_image_loaded (Callable[[Optional[Image.Image], str], None]): 
                Callback function invoked for each loaded image. Receives the loaded PIL Image (or None if loading failed) and the image path.
            on_complete (Optional[Callable[[], None]], optional): 
                Optional callback function invoked once all images have been processed. Defaults to None.
        Returns:
            None
        Notes:
            - Images are loaded asynchronously.
            - If no images are found, the on_complete callback is called immediately (if provided).
            - The on_image_loaded callback is called for each image as it is loaded.
        """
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
        """
        Cancels all pending asynchronous tasks and clears the pending tasks list.
        This method iterates through the collection of pending tasks, cancels each one,
        and then removes all references to them from the internal list to free resources.
        """
        for task in self._pending_tasks:
            task.cancel()
        self._pending_tasks.clear()

    def get_image_count(self, folder_path: str) -> int:
        """
        Returns the number of image files in the specified folder.
        Args:
            folder_path (str): The path to the folder containing images.
        Returns:
            int: The count of image files found in the folder.
        """
        return len(self.get_images(folder_path))
