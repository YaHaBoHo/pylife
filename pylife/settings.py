import os
from pathlib import Path
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, DirectoryPath, Field, PositiveInt

# Constants
PROJECT_DIR: Path = Path(__file__).parent.parent
SETTINGS_PATH_DEFAULT: Path = PROJECT_DIR / "settings.json"
SETTINGS_PATH = os.environ.get("PYLIFE_SETTINGS_PATH", SETTINGS_PATH_DEFAULT)
WORLD_MARGIN: int = 128
BACKGROUND_LAYER: int = 0
BACKGROUND_TILES_SIZE: int = 256
BACKGROUND_TILES_EDGE: list[str] = [
    "bg_edge_01.png",
    "bg_edge_02.png",
    "bg_edge_03.png",
    "bg_edge_04.png",
]
BACKGROUND_TILES_CORNER: list[str] = [
    "bg_corner_01.png",
    "bg_corner_02.png",
    "bg_corner_03.png",
    "bg_corner_04.png",
]
BACKGROUND_TILES_CENTER: list[str] = [
    "bg_center_01.png",
    "bg_center_02.png",
    "bg_center_03.png",
    "bg_center_04.png",
]
BACKGROUND_COLOR: tuple[int, int, int, int] = (27, 104, 143, 255)
CREATURE_LAYER: int = 100
ZOOM_MIN: float = 0.25
ZOOM_MAX: float = 4.0
ZOOM_STEP: float = 1.1  # Zoom factor per scroll step
PANEL_COLOR: tuple[int, int, int, int] = (0, 0, 0, 140)
PANEL_WIDTH: int = 220
PANEL_MARGIN: int = 8  # Between the panel and the window
PANEL_PADDING: int = 10  # Between the panel and its text
PANEL_LINE_HEIGHT: int = 20
PANEL_FONT_SIZE: int = 12


# At least one tile per side, and one in between
WorldSize = Annotated[
    int,
    Field(
        ge=BACKGROUND_TILES_SIZE * 3,
        multiple_of=BACKGROUND_TILES_SIZE,
    ),
]


class Settings(BaseModel):
    """
    Values that can be adjusted to change the simulation and its window.
    """

    # Unknown names are refused, to catch typos
    model_config = ConfigDict(extra="forbid", frozen=True)

    creatures: int = Field(default=100, ge=0)
    path_images: DirectoryPath = PROJECT_DIR / "resources" / "images"
    world_width: WorldSize = 1024 * 4
    world_height: WorldSize = 768 * 4
    window_width: PositiveInt = 1024
    window_height: PositiveInt = 768

    @classmethod
    def from_file(cls, path: str | Path) -> Self:
        """
        Loads settings from a JSON file. Those not in the file keep their default.

        :param path: Path of the file.
        :return: The settings.
        :raises FileNotFoundError: If there is no such file.
        :raises pydantic.ValidationError: If the content of the file is not valid.
        """
        return cls.model_validate_json(Path(path).read_text(encoding="utf-8"))


settings = Settings.from_file(SETTINGS_PATH)
