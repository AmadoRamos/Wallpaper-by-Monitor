import os
import tempfile
import pytest
from pathlib import Path
from PIL import Image
from unittest.mock import MagicMock, patch

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from wallpaper_by_monitor.async_image_loader import AsyncImageLoader


class TestAsyncImageLoader:
    def setup_method(self) -> None:
        self.loader = AsyncImageLoader()

    def test_get_images_filters_extensions(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            valid_files = ["test.png", "image.jpg", "photo.jpeg", "pic.bmp", "img.tiff", "photo.webp"]
            invalid_files = ["document.txt", "readme.md", "archive.zip", "script.py"]

            for fname in valid_files + invalid_files:
                Path(tmpdir, fname).touch()

            images = self.loader.get_images(tmpdir)

            assert len(images) == len(valid_files)
            for img_path in images:
                assert any(img_path.endswith(ext) for ext in valid_files)

    def test_get_images_returns_sorted_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, "c_image.png").touch()
            Path(tmpdir, "a_image.png").touch()
            Path(tmpdir, "b_image.png").touch()

            images = self.loader.get_images(tmpdir)
            filenames = [os.path.basename(p) for p in images]

            assert filenames == sorted(filenames)

    def test_get_images_empty_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            images = self.loader.get_images(tmpdir)
            assert images == []

    def test_get_images_recursive(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, "root.png").touch()

            subdir = Path(tmpdir) / "subdir"
            subdir.mkdir()
            Path(subdir, "nested.png").touch()

            images = self.loader.get_images(tmpdir)
            assert len(images) == 2
            assert any("root.png" in img for img in images)
            assert any("nested.png" in img for img in images)

    def test_blocking_load_returns_image(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "test.png"
            img = Image.new("RGB", (100, 100), color="red")
            img.save(img_path)

            result = self.loader._blocking_load(str(img_path), (50, 50))

            assert result is not None
            assert isinstance(result, Image.Image)

    def test_blocking_load_returns_none_on_error(self) -> None:
        result = self.loader._blocking_load("/nonexistent/path/image.png", (50, 50))
        assert result is None

    def test_blocking_load_invalid_image(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            txt_path = Path(tmpdir) / "fake.png"
            txt_path.write_text("not an image")

            result = self.loader._blocking_load(str(txt_path), (50, 50))
            assert result is None

    def test_get_image_count(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, "a.png").touch()
            Path(tmpdir, "b.jpg").touch()
            Path(tmpdir, "c.txt").touch()

            count = self.loader.get_image_count(tmpdir)
            assert count == 2

    def test_get_image_count_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            count = self.loader.get_image_count(tmpdir)
            assert count == 0

    def test_image_extensions_comprehensive(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            extensions = [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp"]
            for ext in extensions:
                Path(tmpdir, f"test{ext}").touch()

            images = self.loader.get_images(tmpdir)
            assert len(images) == len(extensions)

    def test_image_case_insensitive(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            for ext in ["png", "jpg", "jpeg"]:
                img_path = Path(tmpdir) / f"test.{ext}"
                img = Image.new("RGB", (10, 10), color="red")
                img.save(img_path)

            images = self.loader.get_images(tmpdir)
            assert len(images) == 3

    def test_pending_tasks_initial_empty(self) -> None:
        assert len(self.loader._pending_tasks) == 0

    def test_cancel_pending(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, "test.png").touch()

            task = MagicMock()
            self.loader._pending_tasks.add(task)

            self.loader.cancel_pending()

            assert len(self.loader._pending_tasks) == 0
            task.cancel.assert_called_once()
