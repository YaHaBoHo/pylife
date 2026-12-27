# Constants
WORLD_MARGIN: int = 32
BACKGROUND_LAYER: int = 0
BACKGROUND_TILES_SIZE: int = 256
BACKGROUND_TILES_CENTER: list[str] = [
    "bg_center_01.png",
    "bg_center_02.png",
    "bg_center_03.png",
    "bg_center_04.png",
]
CREATURE_LAYER: int = 100


# Placeholder for now
class Settings:
    path_images: str = "resources/images"
    world_width: int = 1024
    world_height: int = 768
    window_width: int = world_width
    window_height: int = world_height


# Validators
if (
    Settings.window_width % BACKGROUND_TILES_SIZE
    or Settings.window_height % BACKGROUND_TILES_SIZE
):
    raise ValueError(f"World width/height must be multiple of {BACKGROUND_TILES_SIZE}.")


settings = Settings()
