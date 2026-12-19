from __future__ import annotations
from typing import Self, TYPE_CHECKING
import random
from pyglet.sprite import Sprite
from pyglet.graphics import Batch
from pyglet.image import ImageGrid, load as load_image
from pyglet.math import Vec2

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

    def move_to_destination(self, dt: float):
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
        self.move_to_destination(dt)
        # For now
        if self.destination_vec2 is None:
            self.destination_vec2 = Vec2(
                random.randint(0, self.world.width),
                random.randint(0, self.world.height),
            )
            return
