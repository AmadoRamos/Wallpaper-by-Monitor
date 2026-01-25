# Changelog

All notable changes to this project will be documented in this file.

## [1.0.6] - 2026-01-25

### Fixed
- **Memory Leaks**: Integrated comprehensive resource management for PIL `Image` objects. Fixed leaks in core wallpaper generation and asynchronous thumbnail loading.
- **Async Task Management**: Improved tracking of pending asynchronous image loads in `AsyncImageLoader` to prevent ghost tasks and unreleased references.
- **UI Stability**: Resolved `_tkinter.TclError: image "pyimageX" doesn't exist` by implementing robust image reference management and safe transitions in `ThumbnailPreview`.
- **Resource Cleanup**: Added proactive task cancellation and safer image reference handling in UI components when switching between views.
