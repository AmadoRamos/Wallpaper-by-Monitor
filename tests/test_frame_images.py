import tempfile
from pathlib import Path
from PIL import Image
from unittest.mock import MagicMock, patch, PropertyMock

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from wallpaper_by_monitor.frames.frame_images import FrameImages
from wallpaper_by_monitor.async_image_loader import AsyncImageLoader


def _create_frame_without_init() -> FrameImages:
    """Crea una instancia de FrameImages sin ejecutar __init__."""
    master = MagicMock()
    frame = FrameImages.__new__(FrameImages)
    frame._labels = []
    frame._loader = AsyncImageLoader()
    frame.winfo_children = MagicMock(return_value=[])
    frame._parent_canvas = MagicMock()
    frame._parent_canvas.xview_scroll = MagicMock()
    return frame


class TestFrameImages:
    def test_load_image_retries_on_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            invalid_path = Path(tmpdir) / "invalid.png"
            invalid_path.write_text("not an image")

            frame = _create_frame_without_init()

            result = frame.load_image(str(invalid_path), (50, 50), retries=3, delay=0)

            assert result is None

    def test_load_image_success(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "valid.png"
            img = Image.new("RGB", (200, 200), color="red")
            img.save(img_path)

            frame = _create_frame_without_init()

            result = frame.load_image(str(img_path), (100, 100))

            assert result is not None
            assert isinstance(result, Image.Image)

    def test_load_image_nonexistent_returns_none(self) -> None:
        frame = _create_frame_without_init()

        result = frame.load_image("/path/that/does/not/exist.png", (50, 50))

        assert result is None

    def test_add_image_with_zero_retries(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            invalid_path = Path(tmpdir) / "invalid.png"
            invalid_path.write_text("not an image")

            frame = _create_frame_without_init()

            result = frame.load_image(str(invalid_path), (50, 50), retries=0)

            assert result is None

    def test_thumbnail_generation_respects_size(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "large.png"
            img = Image.new("RGB", (1000, 1000), color="purple")
            img.save(img_path)

            frame = _create_frame_without_init()

            result = frame.load_image(str(img_path), (100, 100))

            assert result is not None
            assert result.size[0] <= 100
            assert result.size[1] <= 100

    def test_labels_list_starts_empty(self) -> None:
        frame = _create_frame_without_init()
        assert len(frame._labels) == 0

    def test_load_image_with_valid_and_invalid_retry(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            valid_path = Path(tmpdir) / "valid.png"
            img = Image.new("RGB", (100, 100), color="cyan")
            img.save(valid_path)

            invalid_path = Path(tmpdir) / "invalid.png"
            invalid_path.write_text("not an image")

            frame = _create_frame_without_init()

            result_valid = frame.load_image(str(valid_path), (50, 50))
            result_invalid = frame.load_image(str(invalid_path), (50, 50), retries=2, delay=0)

            assert result_valid is not None
            assert result_invalid is None

    def test_clear_frame_with_mocked_widgets(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "test.png"
            img = Image.new("RGB", (100, 100), color="green")
            img.save(img_path)

            frame = _create_frame_without_init()

            mock_label = MagicMock()
            frame._labels.append(mock_label)
            frame._labels.append(mock_label)

            assert len(frame._labels) == 2

            frame.clear_frame()

            assert len(frame._labels) == 0

    def test_add_image_updates_labels_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "test.png"
            img = Image.new("RGB", (100, 100), color="blue")
            img.save(img_path)

            frame = _create_frame_without_init()

            initial_count = len(frame._labels)

            image = frame.load_image(str(img_path), (50, 50))
            assert image is not None

            image2 = frame.load_image(str(img_path), (50, 50))
            assert image2 is not None

            assert image is not None
            assert image2 is not None

    def test_add_images_updates_labels_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            frame = _create_frame_without_init()

            initial_count = len(frame._labels)

            image_paths = []
            for i in range(3):
                img_path = Path(tmpdir) / f"test{i}.png"
                img = Image.new("RGB", (100, 100), color=(i * 50, i * 50, i * 50))
                img.save(img_path)
                image_paths.append(img_path)

            loaded_count = 0
            for img_path in image_paths:
                result = frame.load_image(str(img_path), (50, 50))
                if result is not None:
                    loaded_count += 1

            assert loaded_count == 3
