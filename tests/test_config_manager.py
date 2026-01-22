import pytest
import json
import tempfile
import os
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from wallpaper_by_monitor.config_manager import ConfigManager, AppConfig


class TestAppConfig:
    def test_default_values(self) -> None:
        config = AppConfig()
        assert config.mode == 1
        assert config.folder_landscape is None
        assert config.folder_portrait is None
        assert config.status == "on"
        assert config.auto_change_enabled == False
        assert config.auto_change_interval == 60
        assert config.auto_change_unit == "minutes"
        assert config.start_with_windows == False
        assert config.notifications_enabled == True
        assert config.notify_config == True
        assert config.notify_wallpaper == True
        assert config.notify_status == True

    def test_custom_values(self) -> None:
        config = AppConfig(
            mode=2,
            folder_landscape="/path/to/landscape",
            folder_portrait="/path/to/portrait",
            status="on",
            auto_change_enabled=True,
            auto_change_interval=30,
            auto_change_unit="hours",
            start_with_windows=True,
            notifications_enabled=True,
            notify_config=True,
            notify_wallpaper=False,
            notify_status=True
        )
        assert config.mode == 2
        assert config.folder_landscape == "/path/to/landscape"
        assert config.folder_portrait == "/path/to/portrait"
        assert config.status == "on"
        assert config.auto_change_enabled == True
        assert config.auto_change_interval == 30
        assert config.auto_change_unit == "hours"
        assert config.start_with_windows == True
        assert config.notifications_enabled == True
        assert config.notify_config == True
        assert config.notify_wallpaper == False
        assert config.notify_status == True

    def test_to_dict(self) -> None:
        config = AppConfig(mode=2, folder_landscape="/landscape")
        data = config.to_dict()
        assert data["mode"] == 2
        assert data["folder_landscape"] == "/landscape"
        assert data["folder_portrait"] is None
        assert data["status"] == "on"
        assert data["auto_change_enabled"] == False
        assert data["auto_change_interval"] == 60
        assert data["auto_change_unit"] == "minutes"
        assert data["start_with_windows"] == False
        assert data["notifications_enabled"] == True
        assert data["notify_config"] == True
        assert data["notify_wallpaper"] == True
        assert data["notify_status"] == True

    def test_from_dict(self) -> None:
        data = {
            "mode": 2,
            "folder_landscape": "/landscape",
            "folder_portrait": "/portrait",
            "status": "on",
            "auto_change_enabled": True,
            "auto_change_interval": 120,
            "auto_change_unit": "hours",
            "start_with_windows": True,
            "notifications_enabled": False,
            "notify_config": True,
            "notify_wallpaper": False,
            "notify_status": True
        }
        config = AppConfig.from_dict(data)
        assert config.mode == 2
        assert config.folder_landscape == "/landscape"
        assert config.folder_portrait == "/portrait"
        assert config.status == "on"
        assert config.auto_change_enabled == True
        assert config.auto_change_interval == 120
        assert config.auto_change_unit == "hours"
        assert config.start_with_windows == True
        assert config.notifications_enabled == False
        assert config.notify_config == True
        assert config.notify_wallpaper == False
        assert config.notify_status == True

    def test_from_dict_with_defaults(self) -> None:
        data = {"mode": 1}
        config = AppConfig.from_dict(data)
        assert config.mode == 1
        assert config.folder_landscape is None
        assert config.folder_portrait is None
        assert config.status == "on"
        assert config.auto_change_enabled == False
        assert config.auto_change_interval == 60
        assert config.auto_change_unit == "minutes"
        assert config.start_with_windows == False
        assert config.notifications_enabled == True
        assert config.notify_config == True
        assert config.notify_wallpaper == True
        assert config.notify_status == True


class TestConfigManager:
    def test_load_with_valid_config(self) -> None:
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            delete=False
        ) as f:
            json.dump({
                "mode": 2,
                "folder_landscape": "/test/landscape",
                "folder_portrait": "/test/portrait",
                "status": "on"
            }, f)
            temp_path = f.name

        try:
            manager = ConfigManager(temp_path)
            config = manager.load()
            assert config.mode == 2
            assert config.folder_landscape == "/test/landscape"
            assert config.folder_portrait == "/test/portrait"
            assert config.status == "on"
        finally:
            os.unlink(temp_path)

    def test_load_with_missing_file(self) -> None:
        manager = ConfigManager("/nonexistent/path/config.json")
        config = manager.load()
        assert config == manager.DEFAULT_CONFIG
        assert config.mode == 1
        assert config.folder_landscape is None

    def test_load_with_invalid_json(self) -> None:
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            delete=False
        ) as f:
            f.write("invalid json {")
            temp_path = f.name

        try:
            manager = ConfigManager(temp_path)
            config = manager.load()
            assert config == manager.DEFAULT_CONFIG
        finally:
            os.unlink(temp_path)

    def test_save_and_load(self) -> None:
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            delete=False
        ) as f:
            temp_path = f.name

        try:
            manager = ConfigManager(temp_path)
            original = AppConfig(
                mode=2,
                folder_landscape="/saved/landscape",
                folder_portrait="/saved/portrait"
            )
            manager.save(original)

            manager2 = ConfigManager(temp_path)
            loaded = manager2.load()
            assert loaded.mode == 2
            assert loaded.folder_landscape == "/saved/landscape"
            assert loaded.folder_portrait == "/saved/portrait"
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)

    def test_update(self) -> None:
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            delete=False
        ) as f:
            json.dump({"mode": 1, "status": "off"}, f)
            temp_path = f.name

        try:
            manager = ConfigManager(temp_path)
            manager.load()
            manager.update(mode=2, folder_landscape="/new/path")
            assert manager.get().mode == 2
            assert manager.get().folder_landscape == "/new/path"
        finally:
            os.unlink(temp_path)

    def test_reset(self) -> None:
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            delete=False
        ) as f:
            json.dump({"mode": 2, "status": "on"}, f)
            temp_path = f.name

        try:
            manager = ConfigManager(temp_path)
            manager.load()
            manager.reset()
            config = manager.get()
            assert config.mode == 1
            assert config.status == "on"
            assert config.auto_change_enabled == False
            assert config.auto_change_interval == 60
            assert config.auto_change_unit == "minutes"
            assert config.start_with_windows == False
        finally:
            os.unlink(temp_path)
