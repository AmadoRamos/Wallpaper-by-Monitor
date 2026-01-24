"""Event bus implementation for inter-component communication in the Wallpaper by Monitor application."""
from typing import Callable, Any, Dict, List
import logging

logger = logging.getLogger(__name__)


class EventBus:
    """
    A singleton EventBus for managing event-based communication between components.
    The EventBus allows different parts of an application to subscribe to, unsubscribe from,
    and publish named events with optional data payloads. Subscribers register callback
    functions to be invoked when specific events are published.
    Attributes:
        _instance (EventBus | None): Singleton instance of the EventBus.
        _subscriptions (Dict[str, List[Callable]]): Mapping of event names to lists of subscriber callbacks.
    Methods:
        subscribe(event: str, callback: Callable) -> None:
            Register a callback to be invoked when the specified event is published.
        unsubscribe(event: str, callback: Callable) -> None:
            Remove a previously registered callback from the specified event.
        publish(event: str, data: Any = None) -> None:
            Publish an event, invoking all registered callbacks with the provided data.
        clear() -> None:
            Remove all event subscriptions from the bus.
    """
    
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
        """
        Subscribe a callback function to a specific event.
        Args:
            event (str): The name of the event to subscribe to.
            callback (Callable): The function to be called when the event is published.
        Returns:
            None
        """
        if event not in self._subscriptions:
            self._subscriptions[event] = []
        if callback not in self._subscriptions[event]:
            self._subscriptions[event].append(callback)

    def unsubscribe(self, event: str, callback: Callable) -> None:
        """
        Unsubscribes a callback function from a specific event.
        Args:
            event (str): The name of the event to unsubscribe from.
            callback (Callable): The callback function to remove from the event's subscription list.
        Returns:
            None
        Notes:
            If the callback is not subscribed to the event, or the event does not exist, no action is taken.
            If the event has no more subscribers after removal, the event is deleted from the subscriptions.
        """
        if event in self._subscriptions and callback in self._subscriptions[event]:
            self._subscriptions[event].remove(callback)
            if not self._subscriptions[event]:
                del self._subscriptions[event]

    def publish(self, event: str, data: Any = None) -> None:
        """
        Publishes an event to all subscribed callbacks.
        Args:
            event (str): The name of the event to publish.
            data (Any, optional): The data to pass to each callback. Defaults to None.
        Returns:
            None
        Logs:
            Errors encountered during callback execution are logged.
        Raises:
            Does not raise, but logs exceptions from callbacks.
        """
        if event in self._subscriptions:
            for callback in self._subscriptions[event]:
                try:
                    callback(data)
                except Exception as e:
                    logger.error(f"Error en callback para evento {event}: {e}")

    def clear(self) -> None:
        """
        Removes all current event subscriptions from the event bus.
        """
        self._subscriptions.clear()


class AppEvents:
    """
    AppEvents is a collection of string constants representing event names used in the application's event bus system.
    Attributes:
        FOLDER_SELECTED (str): Event triggered when a folder is selected.
        MODE_CHANGED (str): Event triggered when the application mode changes.
        CONFIG_SAVED (str): Event triggered when the configuration is saved.
        CONFIG_LOADED (str): Event triggered when the configuration is loaded.
        WALLPAPER_CHANGED (str): Event triggered when the wallpaper is changed.
        ERROR_OCCURRED (str): Event triggered when an error occurs in the application.
    """
    FOLDER_SELECTED = "app:folder:selected"
    MODE_CHANGED = "app:mode:changed"
    CONFIG_SAVED = "app:config:saved"
    CONFIG_LOADED = "app:config:loaded"
    WALLPAPER_CHANGED = "app:wallpaper:changed"
    ERROR_OCCURRED = "app:error:occurred"


event_bus = EventBus()
