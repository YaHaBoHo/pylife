import pyglet
from pyglet.gl import glClearColor
from pyglet.math import Mat4, Vec2
from pyglet.window import key, mouse

from pylife.camera import Camera
from pylife.hud import Hud
from pylife.image import ImageLoader
from pylife.creature import Creature, BATCH_CREATURE
from pylife.world import World, BATCH_WORLD_BACKGROUND
from pylife.settings import BACKGROUND_COLOR, ZOOM_STEP, settings


class Visualiser(pyglet.window.Window):
    """
    Window showing the world, and handling mouse and keyboard.

    :param width: Width of the window.
    :param height: Height of the window.
    :param world: World to show.
    """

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
        self.creature_sprites: list[pyglet.sprite.Sprite] = []
        self.selected_creature: Creature | None = None
        # The camera stays on the selected creature, until dragged away
        self.camera_follows: bool = False
        self.hud = Hud(
            window_size=Vec2(width, height),
            world=world,
            camera=self.camera,
        )
        pyglet.clock.schedule_interval(self.update, 1 / 60)
        # Fills whatever the world does not cover
        glClearColor(*(channel / 255 for channel in BACKGROUND_COLOR))

    def on_draw(self) -> None:
        """
        Draws a frame: the world, then the HUD on top. Called by pyglet.
        """
        self.clear()
        self.view = self.camera.view
        BATCH_WORLD_BACKGROUND.draw()
        BATCH_CREATURE.draw()
        # Screen space: drop the camera transform
        self.view = Mat4()
        self.hud.draw(self.selected_creature)

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """
        Tab selects the next creature, I toggles the world panel, escape deselects
        (or closes the window). Called by pyglet.

        :param symbol: Key pressed.
        :param modifiers: Modifier keys held down.
        """
        if symbol == key.TAB:
            self._select(self.world.creature_after(self.selected_creature))
        elif symbol == key.I:
            self.hud.toggle_world_panel()
        elif symbol == key.ESCAPE and self.selected_creature is not None:
            self._select(None)
        else:
            # Default behaviour: escape closes the window (if nothing is selected)
            super().on_key_press(symbol, modifiers)

    def _select(self, creature: Creature | None) -> None:
        """
        Selects a creature, and makes the camera follow it.

        :param creature: Creature to select, or None to deselect.
        """
        self.selected_creature = creature
        self.camera_follows = creature is not None
        self._follow_selected()

    def _follow_selected(self) -> None:
        """
        Centers the camera on the selected creature, unless it was dragged away.
        """
        if self.camera_follows and self.selected_creature is not None:
            self.camera.center_on(self.selected_creature.location)

    def on_mouse_press(self, x: int, y: int, button: int, modifiers: int) -> None:
        """
        Left click selects the creature under the cursor, or deselects if there is
        none. Called by pyglet.

        :param x: Horizontal position of the cursor, in screen coordinates.
        :param y: Vertical position of the cursor, in screen coordinates.
        :param button: Button pressed.
        :param modifiers: Modifier keys held down.
        """
        if button != mouse.LEFT:
            return
        self._select(self.world.creature_at(self.camera.to_world(Vec2(x, y))))

    def on_mouse_drag(
        self,
        x: int,
        y: int,
        dx: int,
        dy: int,
        buttons: int,
        modifiers: int,
    ) -> None:
        """
        Right drag moves the camera, and stops it from following the selected
        creature. Called by pyglet.

        :param x: Horizontal position of the cursor, in screen coordinates.
        :param y: Vertical position of the cursor, in screen coordinates.
        :param dx: Horizontal distance since the last call.
        :param dy: Vertical distance since the last call.
        :param buttons: Buttons held down.
        :param modifiers: Modifier keys held down.
        """
        if buttons & mouse.RIGHT:
            self.camera_follows = False
            self.camera.pan(Vec2(dx, dy))

    def on_mouse_scroll(
        self,
        x: int,
        y: int,
        scroll_x: float,
        scroll_y: float,
    ) -> None:
        """
        Scrolling zooms in or out, around the cursor. Called by pyglet.

        :param x: Horizontal position of the cursor, in screen coordinates.
        :param y: Vertical position of the cursor, in screen coordinates.
        :param scroll_x: Horizontal scroll steps.
        :param scroll_y: Vertical scroll steps, positive to zoom in.
        """
        self.camera.zoom_at(Vec2(x, y), ZOOM_STEP**scroll_y)

    def start(self) -> None:
        """
        Runs the application, until the window is closed.
        """
        pyglet.app.run()

    def update(self, dt: float) -> None:
        """
        Advances the world, then the camera. Called by pyglet's clock.

        :param dt: Time since the last call, in seconds.
        """
        self.world.tick(dt=dt)
        self._follow_selected()


def main():
    """
    Creates the world and its creatures, then shows them in a window.
    """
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
