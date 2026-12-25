from __future__ import annotations
from typing import Self, TYPE_CHECKING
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
        self.destination: Vec2 | None = None

    @classmethod
    def spawn(cls, world: World, location: Vec2) -> Self:
        return cls(
            world=world,
            img=cls.IMAGES[0],
            x=location.x,
            y=location.y,
            z=100,
            batch=CREATURE_BATCH,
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


# TODO : In loader
# Anchor the images at their center, so that a creature's location is its center.
for _image in Creature.IMAGES:
    _image.anchor_x = _image.width // 2
    _image.anchor_y = _image.height // 2
