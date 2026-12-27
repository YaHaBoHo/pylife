from __future__ import annotations
import random

from typing import Self, TYPE_CHECKING
from pyglet.sprite import Sprite
from pyglet.graphics import Batch
from pyglet.math import Vec2


from pylife.utility import clamp
from pylife.image import ImageLoader
from pylife.settings import CREATURE_LAYER

if TYPE_CHECKING:
    from pylife.world import World


BATCH_CREATURE = Batch()


class Creature(Sprite):

    # TODO : hashable

    # TODO : Not ideal
    IMAGES = ImageLoader.shared().load_grid(
        "sp_creature_25.png",
        rows=1,
        columns=3,
        center_anchor=True,
    )

    def __init__(self, *, world: World, **kwargs):
        super().__init__(**kwargs)
        self.world = world
        # Creature logic
        self.speed: float = 20 + random.random() * 20
        self.destination: Vec2 | None = None

    @classmethod
    def spawn(cls, world: World, location: Vec2) -> Self:
        return cls(
            world=world,
            img=cls.IMAGES[0],
            x=location.x,
            y=location.y,
            z=CREATURE_LAYER,
            batch=BATCH_CREATURE,
        )

    @property
    def location(self) -> Vec2:
        return Vec2(self.x, self.y)

    @property
    def radius(self) -> float:
        return self.width

    def contains(self, point: Vec2) -> bool:
        # Assumes a 1:1 Sprite
        return (point - self.location).length() <= self.radius

    def set_destination(self, location: Vec2) -> None:
        # TODO : => WORLD
        self.destination = Vec2(
            clamp(location.x, 0, self.world.width),
            clamp(location.y, 0, self.world.height),
        )

    def _tick_move(self, dt: float) -> None:
        if self.destination is None:
            return
        normalized_speed = self.speed * dt
        distance = self.destination - self.location
        if distance.length() <= normalized_speed:
            # Within reach, jump to target
            new_location = self.destination
            self.destination = None
        else:
            new_location = self.location + distance.normalize() * normalized_speed
        self.position = (new_location.x, new_location.y, self.z)

    def tick(self, dt: float):
        self._tick_move(dt)
        # For now
        if self.destination is None:
            self.set_destination(self.world.get_random_location())
            return
