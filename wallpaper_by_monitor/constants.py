"""Constants used throughout the Wallpaper by Monitor application."""
import sys
import os
from pathlib import Path
from typing import Final

if getattr(sys, 'frozen', False):
    # En producción (ejecutable), usar AppData para archivos modificables
    USER_DATA_DIR = Path(os.environ.get("APPDATA", "")) / "WallpaperByMonitor"
    BASE_DIR = Path(sys._MEIPASS)
    PROJECT_ROOT = BASE_DIR
else:
    # En desarrollo, usar la raíz del proyecto
    BASE_DIR = Path(__file__).resolve().parent
    PROJECT_ROOT = BASE_DIR.parent
    USER_DATA_DIR = PROJECT_ROOT

USER_DATA_DIR.mkdir(parents=True, exist_ok=True)

IMAGES_DIR = BASE_DIR / "images"
WALLPAPERS_DIR = USER_DATA_DIR / "wallpapers"
CONFIG_PATH = USER_DATA_DIR / "config.json"
VERSION_PATH = PROJECT_ROOT / "VERSION"
LOGS_DIR = USER_DATA_DIR / "logs"


def _get_version() -> str:
    try:
        if VERSION_PATH.exists():
            return VERSION_PATH.read_text().strip()
    except Exception:
        pass
    return "1.0.3"  # Fallback


APP_VERSION: Final = _get_version()

BUTTON_1_PATH = IMAGES_DIR / "boton_1.png"
BUTTON_2_PATH = IMAGES_DIR / "boton_2.png"
FOLDER_ICON_PATH = IMAGES_DIR / "image.png"
FOLDER_ICON_W_PATH = IMAGES_DIR / "image_w.png"
DEFAULT_IMAGE_PATH = IMAGES_DIR / "default.png"
APP_LOGO_PATH = IMAGES_DIR / "logo.png"
APP_ICON_PATH = IMAGES_DIR / "logo.ico"

BUTTON_COLOR: Final = "gray30"
BUTTON_SELECTED_COLOR: Final = "#1976d2"
FG_COLOR_GREEN: Final = "green"
FG_COLOR_GRAY30: Final = "gray30"

BUTTON_SIZE: Final = (250, 250)
FOLDER_ICON_SIZE: Final = (24, 24)
DEFAULT_IMAGE_SIZE: Final = (200, 200)
PORTRAIT_THUMBNAIL_SIZE: Final = (100, 230)
LANDSCAPE_THUMBNAIL_SIZE: Final = (340, 200)
LOAD_IMAGE_SIZE: Final = (50, 50)

BUTTON_SELECT_FOLDER: Final = "Seleccionar Carpeta"
BUTTON_SAVE_CONFIG: Final = "Cambiar Wallpaper"
BUTTON_SETTINGS: Final = "Configuración"
TITLE_SELECT_POSITION: Final = "Elegir Posición"
TITLE_PORTRAIT: Final = "Seleccionar Carpeta Pantalla Ultrawide"
TITLE_LANDSCAPE: Final = "Seleccionar Carpeta Pantalla Normal"
TITLE_SETTINGS: Final = "Configuración Automática"

WINDOW_GEOMETRY: Final = "1000x800"
LOAD_DELAY_MS: Final = 50
IMAGE_LOAD_RETRIES: Final = 5
IMAGE_LOAD_DELAY: Final = 1

CHANGE_INTERVAL_MINUTES: Final = 60
CHANGE_INTERVAL_HOURS: Final = 1


DEFAULT_OUTPUT_FOLDER = WALLPAPERS_DIR


def _get_temp_wallpaper_path() -> Path:
    DEFAULT_OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    combined_path = DEFAULT_OUTPUT_FOLDER / "combined_wallpaper.bmp"
    default_path = DEFAULT_OUTPUT_FOLDER / "default_wallpaper.bmp"
    
    if combined_path.exists():
        return combined_path
    elif default_path.exists():
        return default_path
    else:
        return combined_path


TEMP_WALLPAPER_PATH: Final = _get_temp_wallpaper_path()

SYSTEM_TRAY_ICON_SIZE: Final = 64
PROGRESS_BAR_SPEED: Final = 1.0

MAX_PREVIEW_IMAGES: Final = 5
BUTTON_VIEW_MORE: Final = "Ver más..."

IMAGE_EXTENSIONS: Final[set[str]] = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp"}

MIN_CHANGE_INTERVAL_MINUTES: Final = 1
MAX_CHANGE_INTERVAL_HOURS: Final = 24
MAX_CHANGE_INTERVAL_MINUTES: Final = 60 * MAX_CHANGE_INTERVAL_HOURS

TOAST_APP_NAME: Final = "Wallpaper by Monitor"
TOAST_DURATION_SHORT: Final = "short"
TOAST_DURATION_LONG: Final = "long"

FOLDER_TYPE_PORTRAIT: Final = "portrait"
FOLDER_TYPE_LANDSCAPE: Final = "landscape"
FOLDER_TYPE_PORTRAIT_KEYWORD: Final = "Ultrawide"

MODE_LEFT: Final = 1
MODE_RIGHT: Final = 2

DEFAULT_BG_PATH = IMAGES_DIR / "minecraft-blocks-5120x5120-23838.jpg"
DEFAULT_LOGO_PATH = IMAGES_DIR / "logo.png"
DEFAULT_WALLPAPER_PATH = TEMP_WALLPAPER_PATH