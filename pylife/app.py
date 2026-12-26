import random

# TODO : Namespaced imports or granular?
import pyglet
from pyglet.math import Vec2
from pyglet.shapes import Line
from pyglet.window import mouse
from pyglet.graphics import Batch

from pylife.world import World
from pylife.image import ImageLoader
from pylife.creature import Creature, CREATURE_BATCH

CONSTANT_TILE_SIZE = 256

SETTINGS_WORLD_WIDTH = 1024
SETTINGS_WORLD_HEIGHT = 768
SETTINGS_WINDOW_WIDTH = SETTINGS_WORLD_WIDTH
SETTINGS_WINDOW_HEIGHT = SETTINGS_WORLD_HEIGHT


# TODO : Not here
if (
    SETTINGS_WORLD_WIDTH % CONSTANT_TILE_SIZE
    or SETTINGS_WORLD_HEIGHT % CONSTANT_TILE_SIZE
):
    raise ValueError(
        f"World width and eight must be a multiple of {CONSTANT_TILE_SIZE}."
    )

# TODO : Not here
BACKGROUND_BATCH = Batch()
BACKGROUND_IMAGES_CENTER = ImageLoader.shared().load_many(
    "bg_center_01.png",
    "bg_center_02.png",
    "bg_center_03.png",
    "bg_center_04.png",
)
BACKGROUND_SPRITES: list[pyglet.sprite.Sprite] = []
for _x in range(0, SETTINGS_WORLD_WIDTH, CONSTANT_TILE_SIZE):
    for _y in range(0, SETTINGS_WORLD_HEIGHT, CONSTANT_TILE_SIZE):
        _tile = pyglet.sprite.Sprite(
            img=random.choice(BACKGROUND_IMAGES_CENTER),
            x=_x,
            y=_y,
            z=10,  # Z values as global consts
            batch=BACKGROUND_BATCH,
        )
        BACKGROUND_SPRITES.append(_tile)


class Visualiser(pyglet.window.Window):

    def __init__(self, width: int, height: int, world: World) -> None:
        super().__init__(
            width=width,
            height=height,
            resizable=False,
            caption="pylife",
        )
        self.set_icon(ImageLoader.shared().load("ic_icon_256.png"))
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
        BACKGROUND_BATCH.draw()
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
        width=SETTINGS_WORLD_WIDTH,
        height=SETTINGS_WORLD_HEIGHT,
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
