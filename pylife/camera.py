from pyglet.math import Mat4, Vec2, Vec3

from pylife.settings import ZOOM_MAX, ZOOM_MIN
from pylife.utility import clamp


class Camera:
    """
    Maps world coordinates to screen coordinates, and back.

    :param window_size: Size of the window, in screen units.
    :param world_size: Size of the world, in world units.
    """

    def __init__(self, window_size: Vec2, world_size: Vec2) -> None:
        self.window_size = window_size
        self.world_size = world_size
        # World point shown at the bottom-left corner of the window
        self.position: Vec2 = Vec2(0, 0)
        self.zoom: float = 1.0
        self._constrain()

    @property
    def view(self) -> Mat4:
        """
        World to screen transform, to apply to everything drawn in the world.

        :return: Matrix that translates by -position, then scales by zoom.
        """
        scale = Mat4.from_scale(Vec3(self.zoom, self.zoom, 1))
        translation = Mat4.from_translation(Vec3(-self.position.x, -self.position.y, 0))
        return scale @ translation

    def to_screen(self, point: Vec2) -> Vec2:
        """
        Converts a world point to screen coordinates. Same as the view, for one point.

        :param point: Point in world coordinates.
        :return: The same point in screen coordinates.
        """
        return (point - self.position) * self.zoom

    def to_world(self, point: Vec2) -> Vec2:
        """
        Converts a screen point to world coordinates.

        :param point: Point in screen coordinates.
        :return: The same point in world coordinates.
        """
        return point / self.zoom + self.position

    def zoom_at(self, point: Vec2, factor: float) -> None:
        """
        Zooms by factor, keeping the world point under the screen point in place
        (as far as the position limits allow).

        :param point: Point to keep in place, in screen coordinates.
        :param factor: Multiplies the zoom: above 1 zooms in, below 1 zooms out.
        """
        # Remember what is under the cursor, zoom, then move the frame so that the
        # same thing is under the cursor again: solve to_world(point) = anchor
        anchor = self.to_world(point)
        self.zoom = clamp(self.zoom * factor, ZOOM_MIN, ZOOM_MAX)
        self.position = anchor - point / self.zoom
        self._constrain()

    def pan(self, delta: Vec2) -> None:
        """
        Drags the world by a screen distance.

        :param delta: Distance to drag by, in screen units.
        """
        # Minus: dragging the map right means the frame moves left over it.
        # Divided by zoom: when magnified, a screen pixel covers less of the world.
        self.position -= delta / self.zoom
        self._constrain()

    def center_on(self, point: Vec2) -> None:
        """
        Moves a world point to the middle of the window (as far as the position
        limits allow). Zoom is unchanged.

        :param point: Point to center on, in world coordinates.
        """
        self.position = point - self.window_size / self.zoom / 2
        self._constrain()

    def _constrain(self) -> None:
        """
        Keeps the window inside the world, or centers the world if it is smaller.
        """
        # The window shows window_size / zoom of the world. Spare is what is left
        # outside of it, so how far the frame can slide from 0 before leaving the map.
        # If negative, the world is smaller: put half of the gap on each side.
        spare = self.world_size - self.window_size / self.zoom
        self.position = Vec2(
            clamp(self.position.x, 0, spare.x) if spare.x > 0 else spare.x / 2,
            clamp(self.position.y, 0, spare.y) if spare.y > 0 else spare.y / 2,
        )
