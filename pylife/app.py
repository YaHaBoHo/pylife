# TODO : Namespaced imports or granular?
import pyglet
from pyglet.gl import glClearColor
from pyglet.math import Mat4, Vec2
from pyglet.shapes import Line
from pyglet.window import mouse

from pylife.camera import Camera
from pylife.hud import Hud
from pylife.image import ImageLoader
from pylife.creature import Creature, BATCH_CREATURE
from pylife.world import World, BATCH_WORLD_BACKGROUND
from pylife.settings import BACKGROUND_COLOR, ZOOM_STEP, settings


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
        self.camera = Camera(
            window_size=Vec2(width, height),
            world_size=Vec2(world.width, world.height),
        )
        # TODO : Batch vs Group ?
        self.creature_sprites: list[pyglet.sprite.Sprite] = []
        self.selected_creature: Creature | None = None
        self.hud = Hud(height=height, world=world)
        pyglet.clock.schedule_interval(self.update, 1 / 60)
        # Fills whatever the world does not cover
        glClearColor(*(channel / 255 for channel in BACKGROUND_COLOR))

    def on_draw(self) -> None:
        self.clear()
        self.view = self.camera.view
        BATCH_WORLD_BACKGROUND.draw()
        # TODO : To method
        if selected := self.selected_creature:
            if selected.destination:
                Line(
                    selected.location.x,
                    selected.location.y,
                    selected.destination.x,
                    selected.destination.y,
                ).draw()
        BATCH_CREATURE.draw()
        # Screen space: drop the camera transform
        self.view = Mat4()
        self.hud.draw()

    def on_mouse_press(self, x: int, y: int, button: int, modifiers: int) -> None:
        if button != mouse.LEFT:
            return
        self.selected_creature = self.world.creature_at(
            self.camera.to_world(Vec2(x, y))
        )

    def on_mouse_drag(
        self,
        x: int,
        y: int,
        dx: int,
        dy: int,
        buttons: int,
        modifiers: int,
    ) -> None:
        if buttons & mouse.RIGHT:
            self.camera.pan(Vec2(dx, dy))

    def on_mouse_scroll(
        self,
        x: int,
        y: int,
        scroll_x: float,
        scroll_y: float,
    ) -> None:
        self.camera.zoom_at(Vec2(x, y), ZOOM_STEP**scroll_y)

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
        width=settings.world_width,
        height=settings.world_height,
    )
    for _ in range(settings.creatures):
        world.spawn_creature(world.get_random_location())

    visualiser = Visualiser(
        width=settings.window_width,
        height=settings.window_height,
        world=world,
    )
    visualiser.start()


if __name__ == "__main__":
    main()
