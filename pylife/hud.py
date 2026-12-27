from pyglet.math import Mat4
from pyglet.text import Label
from pyglet.window import Window

from pylife.world import World


class Hud:
    """Screen-space overlay, drawn on top of the world."""

    def __init__(self, window: Window, world: World) -> None:
        self.window = window
        self.world = world
        # TODO : full panel
        self.creature_label = Label(
            "",
            font_size=16,
            x=4,
            y=window.height - 4,
            anchor_y="top",
        )

    def draw(self) -> None:
        # Screen space: drop the camera transform
        self.window.view = Mat4()
        self.creature_label.text = f"Creatures: {len(self.world.creatures):>5}"
        self.creature_label.draw()
