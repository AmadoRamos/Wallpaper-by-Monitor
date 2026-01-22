from PIL import Image, ImageOps
from pathlib import Path
from wallpaper_by_monitor.constants import DEFAULT_WALLPAPER_PATH, DEFAULT_BG_PATH
from wallpaper_by_monitor.main_v2 import get_monitor_info
import ctypes
import logging


logger = logging.getLogger(__name__)


def get_monitors_resolution() -> tuple[int, int]:
    user32 = ctypes.windll.user32
    
    monitors = []
    for i in range(user32.GetSystemMetrics(128)):
        left = user32.GetSystemMetrics(78 + i * 2)
        top = user32.GetSystemMetrics(79 + i * 2)
        width = user32.GetSystemMetrics(78 + i * 2 + 1)
        height = user32.GetSystemMetrics(79 + i * 2 + 1)
        if width > 0 and height > 0:
            monitors.append({'left': left, 'top': top, 'width': width, 'height': height})
    
    if not monitors:
        monitors = [{'left': 0, 'top': 0, 'width': 1920, 'height': 1080}]
    
    min_left = min(m['left'] for m in monitors)
    max_right = max(m['left'] + m['width'] for m in monitors)
    min_top = min(m['top'] for m in monitors)
    max_bottom = max(m['top'] + m['height'] for m in monitors)
    
    total_width = max_right - min_left
    total_height = max_bottom - min_top
    
    return total_width, total_height



def create_default_combined_wallpaper(output_path: Path) -> Path:
    default_image = DEFAULT_BG_PATH
    return create_combined_wallpaper(default_image, output_path)


def create_combined_wallpaper(
    image_path: Path,
    output_path: Path
) -> Path:
    monitor_info = get_monitor_info()
    
    total_width = sum(m['width'] for m in monitor_info)
    max_height = max(m['height'] for m in monitor_info)
    
    sorted_monitors = sorted(enumerate(monitor_info), key=lambda x: x[1]['left'])
    
    combined = Image.new('RGB', (total_width, max_height), (0, 0, 0))
    
    img = Image.open(image_path).convert('RGB')
    
    current_x = 0
    for monitor_index, info in sorted_monitors:
        monitor_img = ImageOps.fit(
            img,
            (info['width'], info['height']),
            Image.Resampling.LANCZOS
        )
        combined.paste(monitor_img, (current_x, max_height - info['height']))
        current_x += info['width']
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    combined.save(output_path, 'BMP', quality=95)
    
    logger.info(f"Combined wallpaper created: {output_path} ({total_width}x{max_height})")
    return output_path


def create_default_wallpaper(
    background_path: Path,
    logo_path: Path,
    output_path: Path,
    logo_size: int = 150,
    logo_margin: int = 30
) -> Path:
    width, height = get_monitors_resolution()
    
    bg = Image.open(background_path).convert('RGB')
    bg = bg.resize((width, height), Image.Resampling.LANCZOS)
    
    logo = Image.open(logo_path).convert('RGBA')
    
    logo_aspect = logo.width / logo.height
    if logo_aspect > 1:
        logo = logo.resize((logo_size, int(logo_size / logo_aspect)), Image.Resampling.LANCZOS)
    else:
        logo = logo.resize((int(logo_size * logo_aspect), logo_size), Image.Resampling.LANCZOS)
    
    x = width - logo.width - logo_margin
    y = height - logo.height - logo_margin
    
    bg.paste(logo, (x, y), logo)
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    bg.save(output_path, 'BMP', quality=95)
    
    logger.info(f"Wallpaper default creado: {output_path} ({width}x{height})")
    return output_path
