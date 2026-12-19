import random
from pylife.creature import Creature


class World:

    SPAWN_MARGIN: int = 32

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self._creatures: list[Creature] = []  # TODO : Set or dict

    @property
    def creatures(self) -> list[Creature]:  # TODO : generator makes sense?
        return self._creatures

    def spawn_creature(self) -> Creature:
        # TODO : Optional x, y, kwargs
        new = Creature.spawn(
            world=self,
            x=random.randint(self.SPAWN_MARGIN, self.width - self.SPAWN_MARGIN),
            y=random.randint(self.SPAWN_MARGIN, self.height - self.SPAWN_MARGIN),
        )
        self._creatures.append(new)
        return new

    def tick(self, dt: float = 1.0) -> None:
        # dt = delta time
        for creature in self.creatures:
            creature.tick(dt)
