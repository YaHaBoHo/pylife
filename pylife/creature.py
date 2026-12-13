from enum import Enum, auto


class CreatureState(Enum):
    WANDERING = auto()


class Creature:

    def __init__(self):
        self.state: CreatureState = CreatureState.WANDERING
