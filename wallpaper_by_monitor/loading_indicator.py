"""Loading indicator component for the Wallpaper by Monitor application."""
from customtkinter import CTkProgressBar
from typing import Optional


class LoadingIndicator:
    """
    A class to manage and display a determinate loading indicator using a progress bar widget.
    Attributes:
        _parent: The parent widget where the progress bar will be placed.
        _row (int): The row position in the grid layout.
        _column (int): The column position in the grid layout (default is 0).
        _orientation (str): The orientation of the progress bar, either "horizontal" or "vertical" (default is "horizontal").
        _determinate_speed (float): The speed at which the progress bar updates (default is 1.0).
        _progress_bar (Optional[CTkProgressBar]): The progress bar widget instance.
        _total (int): The total number of steps for the progress bar.
        _current (int): The current progress value.
    Methods:
        __init__(parent, row, column=0, orientation="horizontal", determinate_speed=1.0):
            Initializes the LoadingIndicator with the specified parent, grid position, orientation, and speed.
        start(total):
            Initializes and displays the progress bar, setting the total number of steps.
        update(increment=1):
            Updates the progress bar by a specified increment (default is 1).
        stop():
            Stops and hides the progress bar, resetting its state.
        reset():
            Resets the progress bar by stopping and clearing its state.
        is_active:
            Returns True if the progress bar is currently active and displayed.
        progress:
            Returns the current progress as a float between 0.0 and 1.0.
    """
    def __init__(
        self,
        parent,
        row: int,
        column: int = 0,
        orientation: str = "horizontal",
        determinate_speed: float = 1.0
    ) -> None:
        self._parent = parent
        self._row = row
        self._column = column
        self._orientation = orientation
        self._determinate_speed = determinate_speed
        self._progress_bar: Optional[CTkProgressBar] = None
        self._total = 0
        self._current = 0

    def _create_progress_bar(self) -> CTkProgressBar:
        """
        Creates and returns a CTkProgressBar widget with the specified orientation, mode, speed, and color.
        Returns:
            CTkProgressBar: A configured progress bar widget as a child of the parent widget.
        """
        return CTkProgressBar(
            self._parent,
            orientation=self._orientation,
            mode="determinate",
            determinate_speed=self._determinate_speed,
            progress_color="#4CAF50"
        )

    def start(self, total: int) -> None:
        """
        Initializes and displays the progress bar for a new operation.
        Args:
            total (int): The total number of steps or items to track progress for.
        Side Effects:
            - Creates the progress bar widget if it does not exist.
            - Resets the current progress to zero.
            - Places the progress bar in the UI grid at the specified row and column.
            - Sets the progress bar's value to 0.
        """
        if self._progress_bar is None:
            self._progress_bar = self._create_progress_bar()

        self._total = total
        self._current = 0

        self._progress_bar.grid(
            row=self._row,
            column=self._column,
            columnspan=2,
            padx=10,
            pady=(0, 5),
            sticky="ew"
        )
        self._progress_bar.set(0)

    def update(self, increment: int = 1) -> None:
        """
        Update the progress bar by a specified increment.
        Args:
            increment (int, optional): The amount to increase the current progress by. Defaults to 1.
        Returns:
            None
        """
        if self._progress_bar is None:
            return

        self._current += increment
        progress = min(self._current / self._total, 1.0)
        self._progress_bar.set(progress)

    def stop(self) -> None:
        """
        Stops and removes the progress bar from the UI, resetting progress tracking variables.
        This method halts the progress bar animation if it exists, removes it from the layout,
        and resets the internal counters for total and current progress to zero.
        """
        if self._progress_bar is not None:
            self._progress_bar.stop()
            self._progress_bar.grid_forget()
            self._progress_bar = None
        self._total = 0
        self._current = 0

    def reset(self) -> None:
        """
        Resets the loading indicator by stopping its current operation.
        This method stops the loading indicator, returning it to its initial state.
        """
        self.stop()

    @property
    def is_active(self) -> bool:
        """
        Check if the loading indicator is currently active.
        Returns:
            bool: True if the progress bar is active (not None), False otherwise.
        """
        return self._progress_bar is not None

    @property
    def progress(self) -> float:
        """
        Calculates and returns the current progress as a float between 0.0 and 1.0.
        Returns:
            float: The ratio of the current progress to the total, or 0.0 if the total is zero.
        """
        if self._total == 0:
            return 0.0
        return self._current / self._total
