from typing import Callable, Any, Dict, List
import logging

logger = logging.getLogger(__name__)


class EventBus:
    _instance: "EventBus | None" = None

    def __new__(cls) -> "EventBus":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._subscriptions: Dict[str, List[Callable]] = {}
        self._initialized = True

    def subscribe(self, event: str, callback: Callable) -> None:
        if event not in self._subscriptions:
            self._subscriptions[event] = []
        if callback not in self._subscriptions[event]:
            self._subscriptions[event].append(callback)

    def unsubscribe(self, event: str, callback: Callable) -> None:
        if event in self._subscriptions and callback in self._subscriptions[event]:
            self._subscriptions[event].remove(callback)
            if not self._subscriptions[event]:
                del self._subscriptions[event]

    def publish(self, event: str, data: Any = None) -> None:
        if event in self._subscriptions:
            for callback in self._subscriptions[event]:
                try:
                    callback(data)
                except Exception as e:
                    logger.error(f"Error en callback para evento {event}: {e}")

    def clear(self) -> None:
        self._subscriptions.clear()


class AppEvents:
    FOLDER_SELECTED = "app:folder:selected"
    MODE_CHANGED = "app:mode:changed"
    CONFIG_SAVED = "app:config:saved"
    CONFIG_LOADED = "app:config:loaded"
    WALLPAPER_CHANGED = "app:wallpaper:changed"
    ERROR_OCCURRED = "app:error:occurred"


event_bus = EventBus()
