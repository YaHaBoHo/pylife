from pyglet.text import Label

from pylife.world import World


class Hud:
    """
    Overlay drawn on top of the world. Expects the view to be in screen space.
    """

    def __init__(self, height: int, world: World) -> None:
        self.world = world
        # TODO : full panel
        self.creature_label = Label(
            "",
            font_size=16,
            x=4,
            y=height - 4,
            anchor_y="top",
        )

    def draw(self) -> None:
        self.creature_label.text = f"Creatures: {len(self.world.creatures):>5}"
        self.creature_label.draw()
