from pyglet.math import Mat4, Vec2, Vec3

from pylife.settings import ZOOM_MAX, ZOOM_MIN
from pylife.utility import clamp

# TODO : ELI5 this


class Camera:
    """
    Maps world coordinates to screen coordinates, and back.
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
        # Applied right to left: translate first, then scale
        scale = Mat4.from_scale(Vec3(self.zoom, self.zoom, 1))
        translation = Mat4.from_translation(Vec3(-self.position.x, -self.position.y, 0))
        return scale @ translation

    def to_world(self, point: Vec2) -> Vec2:
        return point / self.zoom + self.position

    def zoom_at(self, point: Vec2, factor: float) -> None:
        """
        Zooms by factor, keeping the world point under the screen point in place
        (as far as the position limits allow).
        """
        anchor = self.to_world(point)
        self.zoom = clamp(self.zoom * factor, ZOOM_MIN, ZOOM_MAX)
        self.position = anchor - point / self.zoom
        self._constrain()

    def pan(self, delta: Vec2) -> None:
        """
        Drags the world by a screen distance.
        """
        self.position -= delta / self.zoom
        self._constrain()

    def _constrain(self) -> None:
        """
        Keeps the window inside the world, or centers the world if it is smaller.
        """
        # World distance left outside the window, negative if the world is smaller
        spare = self.world_size - self.window_size / self.zoom
        self.position = Vec2(
            clamp(self.position.x, 0, spare.x) if spare.x > 0 else spare.x / 2,
            clamp(self.position.y, 0, spare.y) if spare.y > 0 else spare.y / 2,
        )
