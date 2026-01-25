"""Main module for setting wallpapers by monitor configuration."""
import ctypes
import logging
import random
import winreg
from pathlib import Path
from typing import Any, Optional

from win32api import GetMonitorInfo
from PIL import Image, ImageOps
from ctypes import wintypes

from .config_manager import ConfigManager
from .async_image_loader import AsyncImageLoader
from .constants import TEMP_WALLPAPER_PATH, DEFAULT_WALLPAPER_PATH, DEFAULT_BG_PATH

logger = logging.getLogger(__name__)


def get_folders_from_config() -> tuple[dict[int, str | None], int]:
    """
    Retrieves wallpaper folder paths and mode from the configuration file.
    Returns:
        tuple[dict[int, str | None], int]: 
            A tuple containing:
                - A dictionary mapping orientation (0 for landscape, 1 for portrait) to their respective folder paths (or None if not set).
                - An integer representing the current mode from the configuration.
    """

    config_manager = ConfigManager("config.json")
    config = config_manager.load()
    mode = config.mode

    return {
        0: config.folder_landscape,
        1: config.folder_portrait
    }, mode


def get_image_files(folder: str) -> list[str]:
    if not folder:
        return []
    loader = AsyncImageLoader()
    return loader.get_images(folder)


def get_image_files_with_default(folder: str | None) -> list[str]:
    if not folder:
        if DEFAULT_BG_PATH.exists():
            return [str(DEFAULT_BG_PATH)]
        return []
    loader = AsyncImageLoader()
    return loader.get_images(folder)


def create_combined_wallpaper(
    monitor_info: list[dict[str, int]],
    images_by_monitor: dict[int, str],
    mode: int = 1,
    output_folder: Optional[str] = None
) -> None:
    from .constants import DEFAULT_OUTPUT_FOLDER

    total_width = sum(info['width'] for info in monitor_info)
    max_height = max(info['height'] for info in monitor_info)

    combined_wallpaper = Image.new("RGB", (total_width, max_height), (0, 0, 0))
    try:
        sorted_monitors = sorted(enumerate(monitor_info), key=lambda x: x[1]['left'])

        if mode == 2:
            sorted_monitors = list(reversed(sorted_monitors))
            logger.info("Modo 2: Orden de monitores invertido")

        current_x = 0
        for monitor_index, info in sorted_monitors:
            image_path = images_by_monitor.get(monitor_index)
            if not image_path:
                continue

            with Image.open(image_path) as img:
                img_resized = ImageOps.fit(
                    img,
                    (info['width'], info['height']),
                    Image.Resampling.LANCZOS
                )
                combined_wallpaper.paste(img_resized, (current_x, max_height - info['height']))
                # Explicitly close resized image if it's not the same as 'img'
                if img_resized is not img:
                    img_resized.close()
            
            current_x += info['width']

        output_path = Path(output_folder) if output_folder else DEFAULT_OUTPUT_FOLDER
        output_path.mkdir(parents=True, exist_ok=True)
        combined_wallpaper.save(output_path / "combined_wallpaper.bmp", "BMP")
    finally:
        combined_wallpaper.close()


def set_wallpaper(image_path: str | Path) -> None:
    SPI_SETDESKWALLPAPER = 20
    result = ctypes.windll.user32.SystemParametersInfoW(
        SPI_SETDESKWALLPAPER, 0, str(image_path), 3
    )
    if not result:
        raise RuntimeError(f"Error al cambiar el fondo de pantalla a {image_path}.")


def set_wallpaper_style(style: str = "span") -> None:
    SPI_SETDESKWALLPAPER = 20
    SPIF_UPDATEINIFILE = 0x02
    SPIF_SENDCHANGE = 0x08

    style_map = {
        "fill": "10",
        "fit": "6",
        "extend": "2",
        "span": "22"
    }
    tile_map = {
        "fill": "",
        "fit": "0",
        "extend": "0",
        "span": "0"
    }

    style_value = style_map.get(style, "22")
    tile_value = tile_map.get(style, "0")

    image_path = str(TEMP_WALLPAPER_PATH)

    try:
        key_path = r"Control Panel\Desktop"
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_WRITE)
        winreg.SetValueEx(key, "WallpaperStyle", 0, winreg.REG_SZ, style_value)
        winreg.SetValueEx(key, "TileWallpaper", 0, winreg.REG_SZ, tile_value)
        winreg.SetValueEx(key, "Wallpaper", 0, winreg.REG_SZ, image_path)
        winreg.CloseKey(key)

        result = ctypes.windll.user32.SystemParametersInfoW(
            SPI_SETDESKWALLPAPER, 0, image_path,
            SPIF_UPDATEINIFILE | SPIF_SENDCHANGE
        )

        if not result:
            error_code = ctypes.get_last_error()
            raise RuntimeError(f"SystemParametersInfoW failed with code: {error_code}")

        ctypes.windll.user32.UpdatePerUserSystemParameters(1, True)

        logger.info(f"Wallpaper set with style: {style} (WallpaperStyle={style_value})")

    except Exception as e:
        logger.error(f"Error setting wallpaper style: {e}")
        raise


def get_monitor_info() -> list[dict[str, int]]:
    monitor_info: list[dict[str, int]] = []

    def callback(hmonitor: Any, hdc: Any, lprect: Any, lparam: Any) -> bool:
        info = GetMonitorInfo(hmonitor)
        monitor_info.append({
            'width': info['Monitor'][2] - info['Monitor'][0],
            'height': info['Monitor'][3] - info['Monitor'][1],
            'left': info['Monitor'][0],
            'top': info['Monitor'][1]
        })
        return True

    MonitorEnumProc = ctypes.WINFUNCTYPE(
        ctypes.c_int, wintypes.HMONITOR, wintypes.HDC,
        ctypes.POINTER(wintypes.RECT), wintypes.LPARAM
    )
    ctypes.windll.user32.EnumDisplayMonitors(
        None, None, MonitorEnumProc(callback), None
    )
    return monitor_info


def main() -> None:
    try:
        folders, mode = get_folders_from_config()
        logger.info(f"Modo de configuración: {mode}")
        
        monitor_info = get_monitor_info()
        if not monitor_info:
            logger.error("No se detectaron monitores conectados.")
            return
        
        logger.info(f"Monitores detectados: {len(monitor_info)}")
        
        images_by_monitor: dict[int, str] = {}

        for monitor_index, folder in folders.items():
            if not folder:
                logger.warning(f"Carpeta no configurada para monitor {monitor_index}, usando imagen por defecto")

            images = get_image_files_with_default(folder)
            if not images:
                logger.warning(
                    f"No se encontraron imágenes para el monitor {monitor_index}."
                )
                continue

            images_by_monitor[monitor_index] = random.choice(images)
            logger.info(
                f"Monitor {monitor_index}: {images_by_monitor[monitor_index]}"
            )

        if not images_by_monitor:
            logger.warning("No hay imágenes disponibles para ningún monitor")
            create_combined_wallpaper(monitor_info, {}, mode)
            try:
                set_wallpaper(TEMP_WALLPAPER_PATH)
                logger.info("Fondo de pantalla actualizado correctamente con imagen por defecto.")
            except RuntimeError as e:
                logger.error(f"Error al establecer wallpaper: {e}")
            return

        create_combined_wallpaper(monitor_info, images_by_monitor, mode)

        try:
            set_wallpaper(TEMP_WALLPAPER_PATH)
            logger.info("Fondo de pantalla actualizado correctamente.")
        except RuntimeError as e:
            logger.error(f"Error al establecer wallpaper: {e}")

    except Exception as e:
        logger.exception(f"Error inesperado: {e}")


if __name__ == "__main__":
    main()
