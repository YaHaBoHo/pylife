import random

from pyglet.math import Vec2
from pyglet.graphics import Batch
from pyglet.sprite import Sprite

from pylife.creature import Creature
from pylife.image import ImageLoader
from pylife.settings import (
    BACKGROUND_LAYER,
    BACKGROUND_TILES_SIZE,
    BACKGROUND_TILES_CORNER,
    BACKGROUND_TILES_EDGE,
    BACKGROUND_TILES_CENTER,
    WORLD_MARGIN,
)

BATCH_WORLD_BACKGROUND = Batch()


def get_background(width: int, height: int) -> list[Sprite]:
    # Load tiles
    tiles_corner = ImageLoader.shared().load_many(
        *BACKGROUND_TILES_CORNER,
        center_anchor=True,
    )
    tiles_edge = ImageLoader.shared().load_many(
        *BACKGROUND_TILES_EDGE,
        center_anchor=True,
    )
    tiles_center = ImageLoader.shared().load_many(
        *BACKGROUND_TILES_CENTER,
        center_anchor=True,
    )
    # Tiles are drawn for the left edge / top-left corner, and rotated clockwise.
    # Origin is bottom-left: y = 0 is the bottom row.
    offset = BACKGROUND_TILES_SIZE // 2
    width_tiles = width // BACKGROUND_TILES_SIZE
    height_tiles = height // BACKGROUND_TILES_SIZE
    background: list[Sprite] = []
    # Bottom-left corner
    tile = Sprite(
        img=random.choice(tiles_corner),
        x=offset,
        y=offset,
        z=BACKGROUND_LAYER,
        batch=BATCH_WORLD_BACKGROUND,
    )
    tile.rotation = 270
    background.append(tile)
    # Bottom edge
    for xt in range(1, width_tiles - 1):
        tile = Sprite(
            img=random.choice(tiles_edge),
            x=xt * BACKGROUND_TILES_SIZE + offset,
            y=offset,
            z=BACKGROUND_LAYER,
            batch=BATCH_WORLD_BACKGROUND,
        )
        tile.rotation = 270
        background.append(tile)
    # Bottom-right corner
    tile = Sprite(
        img=random.choice(tiles_corner),
        x=(width_tiles - 1) * BACKGROUND_TILES_SIZE + offset,
        y=offset,
        z=BACKGROUND_LAYER,
        batch=BATCH_WORLD_BACKGROUND,
    )
    tile.rotation = 180
    background.append(tile)
    # Inner rows
    for yt in range(1, height_tiles - 1):
        # Left edge
        tile = Sprite(
            img=random.choice(tiles_edge),
            x=offset,
            y=yt * BACKGROUND_TILES_SIZE + offset,
            z=BACKGROUND_LAYER,
            batch=BATCH_WORLD_BACKGROUND,
        )
        tile.rotation = 0
        background.append(tile)
        # Center tiles
        for xt in range(1, width_tiles - 1):
            tile = Sprite(
                img=random.choice(tiles_center),
                x=xt * BACKGROUND_TILES_SIZE + offset,
                y=yt * BACKGROUND_TILES_SIZE + offset,
                z=BACKGROUND_LAYER,
                batch=BATCH_WORLD_BACKGROUND,
            )
            background.append(tile)
        # Right edge
        tile = Sprite(
            img=random.choice(tiles_edge),
            x=(width_tiles - 1) * BACKGROUND_TILES_SIZE + offset,
            y=yt * BACKGROUND_TILES_SIZE + offset,
            z=BACKGROUND_LAYER,
            batch=BATCH_WORLD_BACKGROUND,
        )
        tile.rotation = 180
        background.append(tile)
    # Top-left corner
    tile = Sprite(
        img=random.choice(tiles_corner),
        x=offset,
        y=(height_tiles - 1) * BACKGROUND_TILES_SIZE + offset,
        z=BACKGROUND_LAYER,
        batch=BATCH_WORLD_BACKGROUND,
    )
    tile.rotation = 0
    background.append(tile)
    # Top edge
    for xt in range(1, width_tiles - 1):
        tile = Sprite(
            img=random.choice(tiles_edge),
            x=xt * BACKGROUND_TILES_SIZE + offset,
            y=(height_tiles - 1) * BACKGROUND_TILES_SIZE + offset,
            z=BACKGROUND_LAYER,
            batch=BATCH_WORLD_BACKGROUND,
        )
        tile.rotation = 90
        background.append(tile)
    # Top-right corner
    tile = Sprite(
        img=random.choice(tiles_corner),
        x=(width_tiles - 1) * BACKGROUND_TILES_SIZE + offset,
        y=(height_tiles - 1) * BACKGROUND_TILES_SIZE + offset,
        z=BACKGROUND_LAYER,
        batch=BATCH_WORLD_BACKGROUND,
    )
    tile.rotation = 90
    background.append(tile)
    return background


class World:

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self._creatures: list[Creature] = []  # TODO : Set or dict?
        self._background = get_background(width, height)

    @property
    def creatures(self) -> list[Creature]:  # TODO : generator makes sense?
        return self._creatures

    def get_random_location(self) -> Vec2:
        return Vec2(
            random.randint(WORLD_MARGIN, self.width - WORLD_MARGIN),
            random.randint(WORLD_MARGIN, self.height - WORLD_MARGIN),
        )

    def spawn_creature(self, location: Vec2) -> Creature:
        new = Creature.spawn(world=self, location=location)
        self._creatures.append(new)
        return new

    def creature_at(self, point: Vec2) -> Creature | None:
        # TODO : entity_at()
        # Most recently spawned creatures are drawn on top, so check them first.
        for creature in reversed(self._creatures):
            if creature.contains(point):
                return creature
        return None

    def tick(self, dt: float = 1.0) -> None:
        # dt = delta time
        for creature in self.creatures:
            creature.tick(dt)
