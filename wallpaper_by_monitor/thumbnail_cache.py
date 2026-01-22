import hashlib
import logging
import os
import sys
from pathlib import Path
from typing import Optional, Tuple
from PIL import Image
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class ThumbnailCache:
    DEFAULT_CACHE_DIR = ".thumbnails"
    DEFAULT_MAX_AGE_DAYS = 30

    def __init__(
        self,
        cache_dir: Optional[Path] = None,
        max_age_days: int = DEFAULT_MAX_AGE_DAYS
    ) -> None:
        if cache_dir is None:
            if getattr(sys, 'frozen', False):
                cache_dir = Path.home() / "AppData" / "Local" / "WallpaperByMonitor" / "thumbnails"
            else:
                cache_dir = Path(__file__).resolve().parent / ".." / "thumbnails"
        self._cache_dir = Path(cache_dir)
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        self._max_age_days = max_age_days

    def _generate_cache_key(
        self,
        image_path: str,
        size: tuple[int, int]
    ) -> str:
        path_hash = hashlib.md5(image_path.encode()).hexdigest()[:16]
        size_str = f"{size[0]}x{size[1]}"
        return f"{path_hash}_{size_str}"

    def _get_cache_path(self, cache_key: str) -> Path:
        return self._cache_dir / f"{cache_key}.jpg"

    def _get_source_mtime(self, image_path: str) -> float:
        try:
            return os.path.getmtime(image_path)
        except OSError:
            return 0

    def _is_valid(self, image_path: str, cache_path: Path) -> bool:
        if not cache_path.exists():
            return False

        source_mtime = self._get_source_mtime(image_path)
        cache_mtime = cache_path.stat().st_mtime

        if cache_mtime < source_mtime:
            logger.debug(f"Cache invalidated: {image_path} was modified")
            return False

        return True

    def get_thumbnail(
        self,
        image_path: str,
        size: tuple[int, int]
    ) -> Optional[Image.Image]:
        if not os.path.exists(image_path):
            logger.warning(f"Image file not found: {image_path}")
            return None

        cache_key = self._generate_cache_key(image_path, size)
        cache_path = self._get_cache_path(cache_key)

        if self._is_valid(image_path, cache_path):
            try:
                with Image.open(cache_path) as image:
                    image.load()
                    logger.debug(f"Cache hit: {image_path}")
                    return image.copy()
            except Exception as e:
                logger.warning(f"Failed to load cached thumbnail: {e}")

        return self._generate_and_cache(image_path, size, cache_path)

    def _generate_and_cache(
        self,
        image_path: str,
        size: tuple[int, int],
        cache_path: Path
    ) -> Optional[Image.Image]:
        try:
            with Image.open(image_path) as image:
                image.thumbnail(size)
                image.load()

                cache_path.parent.mkdir(parents=True, exist_ok=True)
                image.convert("RGB").save(cache_path, "JPEG", quality=85)
                logger.debug(f"Generated thumbnail: {image_path} -> {cache_path}")

                return image.copy()
        except Exception as e:
            logger.error(f"Failed to generate thumbnail for {image_path}: {e}")
            return None

    def get_thumbnail_or_none(
        self,
        image_path: str,
        size: tuple[int, int]
    ) -> Optional[Image.Image]:
        return self.get_thumbnail(image_path, size)

    def invalidate(self, image_path: str) -> bool:
        cache_key = self._generate_cache_key(image_path, (0, 0))
        removed = False

        for cache_file in self._cache_dir.glob(f"{cache_key}*"):
            try:
                cache_file.unlink()
                removed = True
                logger.info(f"Invalidated cache: {cache_file}")
            except OSError as e:
                logger.error(f"Failed to invalidate {cache_file}: {e}")

        return removed

    def cleanup_expired(self, max_age_days: Optional[int] = None) -> int:
        if max_age_days is None:
            max_age_days = self._max_age_days

        cutoff_date = datetime.now() - timedelta(days=max_age_days)
        removed_count = 0

        for cache_file in self._cache_dir.glob("*.jpg"):
            try:
                file_mtime = datetime.fromtimestamp(cache_file.stat().st_mtime)
                if file_mtime < cutoff_date:
                    cache_file.unlink()
                    removed_count += 1
            except OSError as e:
                logger.warning(f"Failed to check {cache_file}: {e}")

        logger.info(f"Cleaned up {removed_count} expired thumbnails")
        return removed_count

    def clear_all(self) -> int:
        removed_count = 0
        for cache_file in self._cache_dir.glob("*.jpg"):
            try:
                cache_file.unlink()
                removed_count += 1
            except OSError as e:
                logger.error(f"Failed to remove {cache_file}: {e}")

        logger.info(f"Cleared {removed_count} cached thumbnails")
        return removed_count

    def get_cache_stats(self) -> dict:
        total_size = 0
        file_count = 0

        for cache_file in self._cache_dir.glob("*.jpg"):
            try:
                total_size += cache_file.stat().st_size
                file_count += 1
            except OSError:
                pass

        return {
            "file_count": file_count,
            "total_size_bytes": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "cache_dir": str(self._cache_dir)
        }

    @property
    def cache_dir(self) -> Path:
        return self._cache_dir


thumbnail_cache = ThumbnailCache()
