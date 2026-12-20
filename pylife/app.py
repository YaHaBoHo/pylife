import pyglet
from pylife.world import World
from pylife.creature import CREATURE_BATCH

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
        # On macOS this sets the Dock icon (title bars have no icon there).
        self.set_icon(
            pyglet.image.load("resources/images/icon_256.png").get_image_data()
        )
        self.world = world
        #
        # dsfjglkdfjsglksdfjglk
        #
        # TODO : Batch vs Group
        self.creature_sprites: list[pyglet.sprite.Sprite] = []
        pyglet.clock.schedule_interval(self.update, 1 / 60)

    def on_draw(self) -> None:
        self.clear()
        CREATURE_BATCH.draw()

    def _fit_viewport(self) -> None:
        # HiDPI fix: the viewport setter scales by self.scale, so this covers
        # the full framebuffer (e.g. 2x on Retina) instead of its bottom-left
        # quarter.
        self.viewport = (0, 0, *self.get_size())

    def on_resize(self, width: int, height: int) -> None:
        self._fit_viewport()

    def on_scale(self, scale: float, dpi: int) -> None:
        self._fit_viewport()

    def start(self) -> None:
        pyglet.app.run()

    def update(self, dt: float) -> None:
        self.world.tick(dt=dt)


def main():

    world = World(
        width=SETTINGS_WINDOW_WIDTH,
        height=SETTINGS_WINDOW_HEIGHT,
    )
    for _ in range(10):
        world.spawn_creature()

    visualiser = Visualiser(
        width=SETTINGS_WINDOW_WIDTH,
        height=SETTINGS_WINDOW_HEIGHT,
        world=world,
    )
    visualiser.start()


if __name__ == "__main__":
    main()
