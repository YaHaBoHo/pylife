from __future__ import annotations

from functools import cache
from typing import Self, TYPE_CHECKING
from pyglet.sprite import Sprite
from pyglet.graphics import Batch
from pyglet.image import ImageData
from pyglet.math import Vec2


from pylife.image import ImageLoader
from pylife.settings import CREATURE_LAYER

if TYPE_CHECKING:
    from pylife.world import World


BATCH_CREATURE = Batch()


class Creature(Sprite):
    """
    Inhabitant of the world, drawn as a sprite.

    :param creature_id: Number identifying the creature in its world.
    :param world: World the creature lives in.
    :param kwargs: Passed to the pyglet sprite.
    """

    def __init__(self, *, creature_id: int, world: World, **kwargs):
        super().__init__(**kwargs)
        self.id = creature_id
        self.world = world
        # Creature logic
        self.speed: float = 20.0
        self.destination: Vec2 | None = None

    @classmethod
    def get_images(cls) -> list[ImageData]:
        """
        Images of the creature. Loaded on first use, then shared by all creatures.

        :return: The images, in the order of the sprite sheet.
        """
        print("CALLED!")
        return ImageLoader.shared().load_grid(
            "sp_creature_25.png",
            rows=1,
            columns=3,
            center_anchor=True,
        )

    @classmethod
    def spawn(cls, creature_id: int, world: World, location: Vec2) -> Self:
        """
        Creates a creature with the default image, ready to be drawn.
        Use World.spawn_creature() to also add it to the world.

        :param creature_id: Number identifying the creature in its world.
        :param world: World the creature lives in.
        :param location: Where to put the creature, in world coordinates.
        :return: The new creature.
        """
        return cls(
            creature_id=creature_id,
            world=world,
            img=cls.get_images()[1],
            x=location.x,
            y=location.y,
            z=CREATURE_LAYER,
            batch=BATCH_CREATURE,
        )

    @property
    def location(self) -> Vec2:
        """
        Center of the creature.

        :return: Location in world coordinates.
        """
        return Vec2(self.x, self.y)

    @property
    def radius(self) -> float:
        """
        Radius of the creature, seen as a circle.

        :return: Radius in world units.
        """
        return self.width / 2

    def contains(self, point: Vec2) -> bool:
        """
        Tells whether a point is inside the creature, seen as a circle.

        :param point: Point in world coordinates.
        :return: True if the point is inside, or on the border.
        """
        # Assumes a 1:1 Sprite
        return (point - self.location).length() <= self.radius

    def set_destination(self, location: Vec2) -> None:
        """
        Makes the creature walk to a location.

        :param location: Where to go, in world coordinates. Brought back inside the
            world if needed.
        """
        self.destination = self.world.clamp_location(location)

    def _tick_move(self, dt: float) -> None:
        """
        Moves towards the destination, and clears it once reached.

        :param dt: Time to simulate, in seconds.
        """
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
        """
        Advances the creature by one step.

        :param dt: Time to simulate, in seconds.
        """
        self._tick_move(dt)
        # TODO 4 : Replace random wandering with actual behaviour
        if self.destination is None:
            self.set_destination(self.world.get_random_location())
            return
