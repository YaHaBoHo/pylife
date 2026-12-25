import pyglet
from pyglet.math import Vec2
from pyglet.shapes import Line
from pyglet.window import mouse
from pylife.world import World
from pylife.creature import Creature, CREATURE_BATCH

SETTINGS_WINDOW_WIDTH = 1024
SETTINGS_WINDOW_HEIGHT = 768


class Visualiser(pyglet.window.Window):

    def __init__(self, width: int, height: int, world: World) -> None:
        super().__init__(
            width=width,
            height=height,
            resizable=False,
            caption="pylife",
        )
        self.set_icon(
            # TODO : Resources path.
            pyglet.image.load("resources/images/icon_256.png").get_image_data()
        )
        self.world = world
        #
        # dsfjglkdfjsglksdfjglk
        #
        # TODO : Batch vs Group
        self.creature_sprites: list[pyglet.sprite.Sprite] = []
        self.selected_creature: Creature | None = None
        pyglet.clock.schedule_interval(self.update, 1 / 60)

    def on_draw(self) -> None:
        self.clear()
        # TODO : To method
        if selected := self.selected_creature:
            if selected.destination:
                Line(
                    selected.location.x,
                    selected.location.y,
                    selected.destination.x,
                    selected.destination.y,
                ).draw()
        CREATURE_BATCH.draw()

    def on_mouse_press(self, x: int, y: int, button: int, modifiers: int) -> None:
        if button != mouse.LEFT:
            return
        self.selected_creature = self.world.creature_at(Vec2(x, y))

    def start(self) -> None:
        pyglet.app.run()

    def update(self, dt: float) -> None:
        self.world.tick(dt=dt)


def main():
    # HiDPI: window size, projection and mouse events all use logical points
    # (e.g. 1024x768), while pyglet renders to the full framebuffer (2x on Retina).
    # Must be set before any window is created.
    pyglet.options.dpi_scaling = "stretch"

    world = World(
        width=SETTINGS_WINDOW_WIDTH,
        height=SETTINGS_WINDOW_HEIGHT,
    )
    for _ in range(10):
        world.spawn_creature(world.get_random_location())

    visualiser = Visualiser(
        width=SETTINGS_WINDOW_WIDTH,
        height=SETTINGS_WINDOW_HEIGHT,
        world=world,
    )
    visualiser.start()


if __name__ == "__main__":
    main()
