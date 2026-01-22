from pathlib import Path
from typing import Final

PATH_TRUNCATE_LENGTH: Final = 50
PATH_ELLIPSIS: Final = "…"


def truncate_path_preserve_parts(path: str | Path, max_length: int = PATH_TRUNCATE_LENGTH) -> str:
    """
    Trunca un path preservando el inicio y el final.
    Ejemplo: /home/user/muchas/carpetas/imagen.png → /home/…/imagen.png
    """
    path_str = str(path)
    if len(path_str) <= max_length:
        return path_str
    
    available = max_length - 1
    
    end_len = available // 2
    start_len = available - end_len
    
    start_part = path_str[:start_len]
    end_part = path_str[-end_len:]
    
    return f"{start_part}{PATH_ELLIPSIS}{end_part}"
