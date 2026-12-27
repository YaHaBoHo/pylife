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
from pylife.utility import clamp

BATCH_WORLD_BACKGROUND = Batch()


def get_tile_side(tile_index: int, tile_count: int) -> int:
    """
    Position along an axis: -1 for the first tile, 1 for the last, 0 in between.
    """
    if tile_index == tile_count - 1:
        return 1
    elif tile_index > 0:
        return 0
    return -1


def get_background(width: int, height: int) -> list[Sprite]:
    loader = ImageLoader.shared()
    corner = loader.load_many(*BACKGROUND_TILES_CORNER, center_anchor=True)
    edge = loader.load_many(*BACKGROUND_TILES_EDGE, center_anchor=True)
    center = loader.load_many(*BACKGROUND_TILES_CENTER, center_anchor=True)

    # (horizontal side, vertical side) => (images, clockwise rotation)
    # Images are drawn for the left edge / top-left corner. Origin is bottom-left.
    tiles = {
        (-1, 1): (corner, 0),
        (0, 1): (edge, 90),
        (1, 1): (corner, 90),
        (-1, 0): (edge, 0),
        (0, 0): (center, 0),
        (1, 0): (edge, 180),
        (-1, -1): (corner, 270),
        (0, -1): (edge, 270),
        (1, -1): (corner, 180),
    }

    columns = width // BACKGROUND_TILES_SIZE
    rows = height // BACKGROUND_TILES_SIZE
    offset = BACKGROUND_TILES_SIZE // 2
    background: list[Sprite] = []
    for row in range(rows):
        for column in range(columns):
            images, rotation = tiles[
                get_tile_side(column, columns),
                get_tile_side(row, rows),
            ]
            # TODO : Faint lines between tiles when scaled (Retina, zoom).
            #        Texture filtering? Try GL_NEAREST, or padding around tiles.
            sprite = Sprite(
                img=random.choice(images),
                x=column * BACKGROUND_TILES_SIZE + offset,
                y=row * BACKGROUND_TILES_SIZE + offset,
                z=BACKGROUND_LAYER,
                batch=BATCH_WORLD_BACKGROUND,
            )
            sprite.rotation = rotation
            background.append(sprite)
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

    def clamp_location(self, location: Vec2) -> Vec2:
        """
        Closest location inside the world.
        """
        return Vec2(
            clamp(location.x, 0, self.width),
            clamp(location.y, 0, self.height),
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
