from customtkinter import CTkProgressBar
from typing import Optional


class LoadingIndicator:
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
        return CTkProgressBar(
            self._parent,
            orientation=self._orientation,
            mode="determinate",
            determinate_speed=self._determinate_speed,
            progress_color="#4CAF50"
        )

    def start(self, total: int) -> None:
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
        if self._progress_bar is None:
            return

        self._current += increment
        progress = min(self._current / self._total, 1.0)
        self._progress_bar.set(progress)

    def stop(self) -> None:
        if self._progress_bar is not None:
            self._progress_bar.stop()
            self._progress_bar.grid_forget()
            self._progress_bar = None
        self._total = 0
        self._current = 0

    def reset(self) -> None:
        self.stop()

    @property
    def is_active(self) -> bool:
        return self._progress_bar is not None

    @property
    def progress(self) -> float:
        if self._total == 0:
            return 0.0
        return self._current / self._total
