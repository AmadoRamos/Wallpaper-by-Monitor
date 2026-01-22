# AGENTS.md - Wallpaper By Monitor

## Project Overview

Wallpaper By Monitor is a Python desktop application that manages wallpapers for multi-monitor setups on Windows. It allows users to set different wallpapers for each monitor with support for both landscape and portrait orientations.

## Tech Stack

- **Language**: Python 3.x
- **GUI Framework**: customtkinter (modern Tkinter wrapper)
- **Image Processing**: PIL (Pillow)
- **Configuration**: JSON-based config files
- **Packaging**: PyInstaller (wallpaper_by_monitor.spec)
- **Testing**: pytest

## Project Structure

```
wallpaper_by_monitor/
├── main.py              # Main application entry point
├── main_v2.py           # New version of main application
├── config_manager.py    # Configuration file management
├── async_image_loader.py # Asynchronous image loading
├── event_bus.py         # Event-driven architecture
├── system_tray.py       # System tray integration
├── loading_indicator.py # Loading UI component
├── logging_config.py    # Logging configuration
├── thumbnail_cache.py   # Image thumbnail caching
├── toast_notifier.py    # Windows toast notifications
├── constants.py         # Application constants
├── frames/              # Frame/image handling modules
├── images/              # Image resources
├── utils/               # Utility functions
└── wallpaper_by_monitor.spec  # PyInstaller spec file

tests/
├── test_config_manager.py
├── test_async_image_loader.py
├── test_event_bus.py
├── test_exception_handling.py
├── test_frame_config_validation.py
└── test_frame_images.py

config.json              # User configuration file
```

## Development Guidelines

### Code Style

- Follow PEP 8 style guidelines
- Use type hints for function signatures
- Maximum line length: 100 characters
- Use descriptive variable and function names

### Testing

- All new features must include unit tests
- Place tests in the `tests/` directory
- Run tests with: `pytest tests/`
- Maintain test coverage above 80%

### Configuration Management

- Configuration is stored in `config.json`
- Use `ConfigManager` class for all config operations
- Never hardcode configuration values
- Default config values are defined in `constants.py`

### Image Handling

- Use `AsyncImageLoader` for non-blocking image loading
- Image paths are stored relative to configuration folders
- Supported formats: JPG, PNG, BMP, GIF
- Use `ThumbnailCache` for performance optimization

### Event System

- Use `EventBus` for cross-component communication
- Event names should be descriptive and consistent
- Subscribe to events using `@EventBus.on('event_name')`

### Logging

- Use the `logging_config` module for logging setup
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Include context information in log messages
- Never log sensitive information (passwords, API keys, etc.)

## Build and Release

### Creating Executable

```bash
pyinstaller wallpaper_by_monitor.spec
```

The spec file is configured to:
- Include all necessary modules and dependencies
- Set application icon and metadata
- Create a single-file executable

### Environment Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/Scripts/activate  # Linux/Mac
.\venv\Scripts\activate       # Windows

# Install dependencies
pip install -r requirements.txt
```

## Common Tasks

### Adding a New Monitor Feature

1. Create the feature in the appropriate module
2. Add configuration handling in `config_manager.py`
3. Update `constants.py` if new defaults are needed
4. Add unit tests in `tests/`
5. Update this AGENTS.md if needed

### Debugging Wallpaper Changes

1. Enable DEBUG logging level
2. Check logs for image path resolution
3. Verify monitor detection in Windows
4. Test with simple images first

### Modifying Configuration Schema

1. Update `ConfigManager.load_config()` for backward compatibility
2. Add migration logic if needed
3. Update `constants.py` with new default values
4. Add tests for new configuration options

## Code References

- Main application: `wallpaper_by_monitor/main.py:1`
- Configuration: `wallpaper_by_monitor/config_manager.py:1`
- Event system: `wallpaper_by_monitor/event_bus.py:1`
- Constants: `wallpaper_by_monitor/constants.py:1`
