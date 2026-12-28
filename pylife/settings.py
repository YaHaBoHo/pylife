# Constants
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


# TODO 6 : Load from a JSON file, validated with pydantic
class Settings:
    """
    Values that can be adjusted to change the simulation and its window.
    """

    creatures: int = 100
    path_images: str = "resources/images"
    world_width: int = 1024 * 4
    world_height: int = 768 * 4
    window_width: int = 1024
    window_height: int = 768


# Validators
if (
    Settings.world_width < BACKGROUND_TILES_SIZE * 3
    or Settings.world_height < BACKGROUND_TILES_SIZE * 3
):
    raise ValueError(
        f"World width/height must be at least {BACKGROUND_TILES_SIZE * 3}."
    )

if (
    Settings.world_width % BACKGROUND_TILES_SIZE
    or Settings.world_height % BACKGROUND_TILES_SIZE
):
    raise ValueError(f"World width/height must be multiple of {BACKGROUND_TILES_SIZE}.")


settings = Settings()
