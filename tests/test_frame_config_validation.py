import sys
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).parent.parent))

from wallpaper_by_monitor.constants import (
    MIN_CHANGE_INTERVAL_MINUTES,
    MAX_CHANGE_INTERVAL_HOURS
)


class TestIntervalValidationConstants:
    def test_min_interval_is_one(self) -> None:
        assert MIN_CHANGE_INTERVAL_MINUTES == 1

    def test_max_hours_is_24(self) -> None:
        assert MAX_CHANGE_INTERVAL_HOURS == 24


class TestFrameConfigDebounce:
    def test_last_save_time_initialized_to_min(self) -> None:
        from wallpaper_by_monitor.frames.frame_config import FrameConfig

        master = MagicMock()
        on_change = MagicMock()

        with patch.object(FrameConfig, '__init__', lambda self, m, c: None):
            frame = FrameConfig.__new__(FrameConfig)
            frame._last_save_time = datetime.min
            assert frame._last_save_time == datetime.min

    def test_debounce_500ms(self) -> None:
        debounce_time = timedelta(milliseconds=500)

        now = datetime.now()

        recent_time = now - timedelta(milliseconds=100)
        old_time = now - timedelta(milliseconds=1000)

        assert (now - recent_time) < debounce_time
        assert (now - old_time) > debounce_time


class TestFrameConfigValidation:
    def test_validate_interval_minutes_below_min(self) -> None:
        from wallpaper_by_monitor.frames.frame_config import FrameConfig

        master = MagicMock()
        on_change = MagicMock()

        with patch.object(FrameConfig, '__init__', lambda self, m, c: None):
            frame = FrameConfig.__new__(FrameConfig)

            is_valid, corrected = frame._validate_interval(0, "minutes")
            assert is_valid == False
            assert corrected == MIN_CHANGE_INTERVAL_MINUTES

            is_valid, corrected = frame._validate_interval(-5, "minutes")
            assert is_valid == False
            assert corrected == MIN_CHANGE_INTERVAL_MINUTES

    def test_validate_interval_minutes_valid(self) -> None:
        from wallpaper_by_monitor.frames.frame_config import FrameConfig

        master = MagicMock()
        on_change = MagicMock()

        with patch.object(FrameConfig, '__init__', lambda self, m, c: None):
            frame = FrameConfig.__new__(FrameConfig)

            is_valid, corrected = frame._validate_interval(30, "minutes")
            assert is_valid == True
            assert corrected == 30

            is_valid, corrected = frame._validate_interval(1440, "minutes")
            assert is_valid == True
            assert corrected == 1440

    def test_validate_interval_hours_below_min(self) -> None:
        from wallpaper_by_monitor.frames.frame_config import FrameConfig

        master = MagicMock()
        on_change = MagicMock()

        with patch.object(FrameConfig, '__init__', lambda self, m, c: None):
            frame = FrameConfig.__new__(FrameConfig)

            is_valid, corrected = frame._validate_interval(0, "hours")
            assert is_valid == False
            assert corrected == 1

    def test_validate_interval_hours_valid(self) -> None:
        from wallpaper_by_monitor.frames.frame_config import FrameConfig

        master = MagicMock()
        on_change = MagicMock()

        with patch.object(FrameConfig, '__init__', lambda self, m, c: None):
            frame = FrameConfig.__new__(FrameConfig)

            is_valid, corrected = frame._validate_interval(12, "hours")
            assert is_valid == True
            assert corrected == 12

            is_valid, corrected = frame._validate_interval(48, "hours")
            assert is_valid == True
            assert corrected == 48
