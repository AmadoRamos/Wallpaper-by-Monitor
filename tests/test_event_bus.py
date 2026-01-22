import pytest
from pathlib import Path
from unittest.mock import MagicMock

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from wallpaper_by_monitor.event_bus import EventBus, AppEvents


class TestEventBus:
    def setup_method(self) -> None:
        EventBus._instance = None

    def test_singleton_pattern(self) -> None:
        bus1 = EventBus()
        bus2 = EventBus()
        assert bus1 is bus2

    def test_subscribe(self) -> None:
        bus = EventBus()
        callback = MagicMock()
        bus.subscribe("test:event", callback)
        assert callback in bus._subscriptions["test:event"]

    def test_unsubscribe(self) -> None:
        bus = EventBus()
        callback = MagicMock()
        bus.subscribe("test:event", callback)
        bus.unsubscribe("test:event", callback)
        assert "test:event" not in bus._subscriptions

    def test_publish_with_data(self) -> None:
        bus = EventBus()
        callback = MagicMock()
        bus.subscribe("test:event", callback)
        bus.publish("test:event", {"key": "value"})
        callback.assert_called_once_with({"key": "value"})

    def test_publish_without_data(self) -> None:
        bus = EventBus()
        callback = MagicMock()
        bus.subscribe("test:event", callback)
        bus.publish("test:event")
        callback.assert_called_once_with(None)

    def test_publish_no_subscribers(self) -> None:
        bus = EventBus()
        bus.publish("test:event", "data")

    def test_multiple_subscribers(self) -> None:
        bus = EventBus()
        callback1 = MagicMock()
        callback2 = MagicMock()
        bus.subscribe("test:event", callback1)
        bus.subscribe("test:event", callback2)
        bus.publish("test:event", "data")
        callback1.assert_called_once_with("data")
        callback2.assert_called_once_with("data")

    def test_clear(self) -> None:
        bus = EventBus()
        bus.subscribe("event1", MagicMock())
        bus.subscribe("event2", MagicMock())
        bus.clear()
        assert len(bus._subscriptions) == 0

    def test_subscribe_same_callback_twice(self) -> None:
        bus = EventBus()
        callback = MagicMock()
        bus.subscribe("test:event", callback)
        bus.subscribe("test:event", callback)
        assert len(bus._subscriptions["test:event"]) == 1

    def test_callback_exception_does_not_break(self) -> None:
        bus = EventBus()
        def failing_callback(data: str) -> None:
            raise ValueError("Test error")

        working_callback = MagicMock()
        bus.subscribe("test:event", failing_callback)
        bus.subscribe("test:event", working_callback)
        bus.publish("test:event", "data")
        working_callback.assert_called_once_with("data")

    def test_app_events_constants(self) -> None:
        assert AppEvents.FOLDER_SELECTED == "app:folder:selected"
        assert AppEvents.MODE_CHANGED == "app:mode:changed"
        assert AppEvents.CONFIG_SAVED == "app:config:saved"
        assert AppEvents.CONFIG_LOADED == "app:config:loaded"
        assert AppEvents.WALLPAPER_CHANGED == "app:wallpaper:changed"
        assert AppEvents.ERROR_OCCURRED == "app:error:occurred"
