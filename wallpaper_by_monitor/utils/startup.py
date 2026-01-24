import sys
import winreg
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "Wallpaper by Monitor"


def get_exe_path() -> str:
    if getattr(sys, 'frozen', False):
        return f'"{sys.executable}" --minimized'
    return f'"{sys.executable}" "{Path(__file__).parent.parent / "main.py"}" --minimized'


def is_startup_enabled() -> bool:
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ)
        try:
            value, _ = winreg.QueryValueEx(key, APP_NAME)
            winreg.CloseKey(key)
            # Check if the path is in the value (to handle potential quoting/args differences)
            expected = get_exe_path()
            return value.strip() == expected.strip()
        except FileNotFoundError:
            winreg.CloseKey(key)
            return False
    except Exception as e:
        logger.error(f"Error checking startup status: {e}")
        return False


def set_startup(enabled: bool) -> bool:
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_WRITE)
        if enabled:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, get_exe_path())
            logger.info("Auto-arranque habilitado")
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
                logger.info("Auto-arranque deshabilitado")
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
        return True
    except Exception as e:
        logger.error(f"Error setting startup: {e}")
        return False


def remove_startup_entry() -> bool:
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_WRITE)
        try:
            winreg.DeleteValue(key, APP_NAME)
            logger.info("Entrada de auto-arranque eliminada")
        except FileNotFoundError:
            pass
        winreg.CloseKey(key)
        return True
    except Exception as e:
        logger.error(f"Error removing startup entry: {e}")
        return False
