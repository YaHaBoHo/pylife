from pyglet.math import Mat4, Vec2, Vec3


class Camera:
    """
    Maps world coordinates to screen coordinates, and back.
    """

    def __init__(self) -> None:
        # World point shown at the bottom-left corner of the window
        self.position: Vec2 = Vec2(0, 0)

    @property
    def view(self) -> Mat4:
        return Mat4.from_translation(Vec3(-self.position.x, -self.position.y, 0))

    def to_world(self, point: Vec2) -> Vec2:
        return point + self.position
