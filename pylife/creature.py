from __future__ import annotations
from typing import Self, TYPE_CHECKING
import random
from pyglet.sprite import Sprite
from pyglet.graphics import Batch
from pyglet.image import ImageGrid, load as load_image
from pyglet.math import Vec2

from pylife.utility import clamp

if TYPE_CHECKING:
    from pylife.world import World


CREATURE_BATCH = Batch()


class Creature(Sprite):

    # TODO : hashable

    # TODO : Not ideal
    IMAGES = ImageGrid(
        load_image(filename="resources/images/creature_25.png"),
        rows=1,
        columns=3,
    )

    def __init__(self, *, world: World, **kwargs):
        super().__init__(**kwargs)
        self.world = world
        # Creature logic
        self.speed: float = 25.0
        self.destination_vec2: Vec2 | None = None

    @classmethod
    def spawn(cls, world: World, x: float, y: float) -> Self:
        return cls(
            world=world,
            img=cls.IMAGES[0],
            x=x,
            y=y,
            z=100,
            batch=CREATURE_BATCH,
        )

    @property
    def position_vec2(self) -> Vec2:
        return Vec2(self.x, self.y)

    def set_destination(self, x: float, y: float):
        # TODO : => WORLD
        self.destination_vec2 = Vec2(
            clamp(x, 0, self.world.width),
            clamp(y, 0, self.world.height),
        )

    def _tick_move(self, dt: float):
        if self.destination_vec2 is None:
            return
        normalized_speed = self.speed * dt
        distance = self.destination_vec2 - self.position_vec2
        if distance.length() <= normalized_speed:
            # Within reach, jump to target
            position = self.destination_vec2
            self.destination_vec2 = None
        else:
            position = self.position_vec2 + distance.normalize() * normalized_speed
        self.position = (position.x, position.y, self.z)

    def tick(self, dt: float):
        self._tick_move(dt)
        # For now
        if self.destination_vec2 is None:
            self.set_destination(
                random.randint(0, self.world.width),
                random.randint(0, self.world.height),
            )
            return
