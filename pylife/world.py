import random
from collections import deque
from itertools import count
from time import perf_counter

from pyglet.math import Vec2
from pyglet.graphics import Batch
from pyglet.sprite import Sprite

from pylife.creature import Creature
from pylife.image import ImageLoader, clamp_image_edges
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
    Tells whether a tile is on a side of the world, along one axis.

    :param tile_index: Index of the tile along the axis.
    :param tile_count: Number of tiles along the axis.
    :return: -1 for the first tile, 1 for the last, 0 in between.
    """
    if tile_index == tile_count - 1:
        return 1
    elif tile_index > 0:
        return 0
    return -1


def get_background(width: int, height: int) -> list[Sprite]:
    """
    Covers the world with random tiles: coast on the sides, land in between.

    :param width: Width of the world, a multiple of the tile size.
    :param height: Height of the world, a multiple of the tile size.
    :return: Sprites of the tiles. Keep them, or they will not be drawn.
    """
    loader = ImageLoader.shared()
    corner = loader.load_many(*BACKGROUND_TILES_CORNER, center_anchor=True)
    edge = loader.load_many(*BACKGROUND_TILES_EDGE, center_anchor=True)
    center = loader.load_many(*BACKGROUND_TILES_CENTER, center_anchor=True)
    for image in corner + edge + center:
        clamp_image_edges(image)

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
    """
    Holds the creatures, and makes time pass for them.

    :param width: Width of the world, a multiple of the background tile size.
    :param height: Height of the world, a multiple of the background tile size.
    """

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.time: float = 0.0  # Simulated seconds
        self.tick_count: int = 0
        # Real time of the latest ticks, to measure their rate
        self._tick_times: deque[float] = deque(maxlen=60)
        self._creature_ids = count(1)
        self._creatures: list[Creature] = []
        self._background = get_background(width, height)

    @property
    def creatures(self) -> list[Creature]:
        """
        Creatures living in the world.

        :return: The creatures, in spawn order.
        """
        return self._creatures

    @property
    def ticks_per_second(self) -> float:
        """
        Rate of the simulation, in real time, averaged over the latest ticks.

        :return: Ticks per second, or 0 before the second tick.
        """
        if len(self._tick_times) < 2:
            return 0.0
        elapsed = self._tick_times[-1] - self._tick_times[0]
        return (len(self._tick_times) - 1) / elapsed

    def get_random_location(self) -> Vec2:
        """
        Picks a random location, away from the sides of the world.

        :return: Location in world coordinates.
        """
        return Vec2(
            random.randint(WORLD_MARGIN, self.width - WORLD_MARGIN),
            random.randint(WORLD_MARGIN, self.height - WORLD_MARGIN),
        )

    def clamp_location(self, location: Vec2) -> Vec2:
        """
        Closest location inside the world.

        :param location: Location in world coordinates.
        :return: The same location, or the closest one if it is outside.
        """
        return Vec2(
            clamp(location.x, 0, self.width),
            clamp(location.y, 0, self.height),
        )

    def spawn_creature(self, location: Vec2) -> Creature:
        """
        Adds a new creature to the world.

        :param location: Where to put the creature, in world coordinates.
        :return: The new creature.
        """
        new = Creature.spawn(
            creature_id=next(self._creature_ids),
            world=self,
            location=location,
        )
        self._creatures.append(new)
        return new

    def creature_at(self, point: Vec2) -> Creature | None:
        """
        Finds the creature at a point, the one drawn on top if there are several.

        :param point: Point in world coordinates.
        :return: The creature, or None if there is none.
        """
        # TODO 8 : entity_at()
        # Most recently spawned creatures are drawn on top, so check them first.
        for creature in reversed(self._creatures):
            if creature.contains(point):
                return creature
        return None

    def creature_after(self, creature: Creature | None) -> Creature | None:
        """
        Next creature in spawn order, back to the first one after the last.

        :param creature: Current creature, or None to get the first one.
        :return: The next creature, or None if the world has no creatures.
        """
        if not self._creatures:
            return None
        if creature is None:
            return self._creatures[0]
        index = self._creatures.index(creature) + 1
        return self._creatures[index % len(self._creatures)]

    def tick(self, dt: float = 1.0) -> None:
        """
        Advances the world and its creatures by one step.

        :param dt: Time to simulate, in seconds.
        """
        # dt = delta time
        self.time += dt
        self.tick_count += 1
        self._tick_times.append(perf_counter())
        for creature in self.creatures:
            creature.tick(dt)
