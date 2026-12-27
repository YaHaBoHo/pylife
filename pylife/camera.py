from pyglet.math import Mat4, Vec2, Vec3

from pylife.settings import ZOOM_MAX, ZOOM_MIN
from pylife.utility import clamp

# TODO : ELI5 this


class Camera:
    """
    Maps world coordinates to screen coordinates, and back.
    """

    def __init__(self) -> None:
        # World point shown at the bottom-left corner of the window
        self.position: Vec2 = Vec2(0, 0)
        self.zoom: float = 1.0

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
        Zooms by factor, keeping the world point under the screen point in place.
        """
        anchor = self.to_world(point)
        self.zoom = clamp(self.zoom * factor, ZOOM_MIN, ZOOM_MAX)
        self.position = anchor - point / self.zoom
