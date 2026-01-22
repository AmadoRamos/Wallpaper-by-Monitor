import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from wallpaper_by_monitor.async_image_loader import AsyncImageLoader


class TestBlockingLoadExceptions:
    def setup_method(self) -> None:
        self.loader = AsyncImageLoader()

    def test_blocking_load_file_not_found(self) -> None:
        result = self.loader._blocking_load("/nonexistent/path/image.png", (50, 50))
        assert result is None

    def test_blocking_load_permission_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            import os
            img_path = Path(tmpdir) / "test.png"
            img_path.write_text("test")

            if os.name == "nt":
                import subprocess
                subprocess.run(["icacls", str(img_path), "/deny", "Everyone:(R)"],
                              capture_output=True, check=False)

            try:
                result = self.loader._blocking_load(str(img_path), (50, 50))
                assert result is None
            finally:
                if os.name == "nt":
                    subprocess.run(["icacls", str(img_path), "/grant", "Everyone:(R)"],
                                  capture_output=True, check=False)

    def test_blocking_load_corrupted_image(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "corrupted.png"
            img_path.write_text("not an image")

            result = self.loader._blocking_load(str(img_path), (50, 50))
            assert result is None

    def test_blocking_load_valid_image(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            from PIL import Image
            img_path = Path(tmpdir) / "valid.png"
            img = Image.new("RGB", (100, 100), color="red")
            img.save(img_path)

            result = self.loader._blocking_load(str(img_path), (50, 50))
            assert result is not None
            assert isinstance(result, Image.Image)

    def test_blocking_load_empty_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "empty.png"
            img_path.write_text("")

            result = self.loader._blocking_load(str(img_path), (50, 50))
            assert result is None
