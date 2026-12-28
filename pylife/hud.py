from collections.abc import Callable
from datetime import timedelta

from pyglet.graphics import Batch, Group
from pyglet.math import Vec2
from pyglet.shapes import Line, Rectangle
from pyglet.text import Label

from pylife.camera import Camera
from pylife.creature import Creature
from pylife.settings import (
    PANEL_COLOR,
    PANEL_FONT_SIZE,
    PANEL_LINE_HEIGHT,
    PANEL_MARGIN,
    PANEL_PADDING,
    PANEL_WIDTH,
)
from pylife.world import World

# Panel rows: label => function returning the text to show.
# To show something new, add a line here.
CREATURE_ROWS: dict[str, Callable[[Creature], str]] = {
    "Id": lambda creature: str(creature.id),
    "Position": lambda creature: f"{creature.x:.0f}, {creature.y:.0f}",
}
WORLD_ROWS: dict[str, Callable[[World], str]] = {
    "Time": lambda world: str(timedelta(seconds=int(world.time))),
    "Ticks": lambda world: str(world.tick_count),
    "Ticks/s": lambda world: f"{world.ticks_per_second:.0f}",
    "Creatures": lambda world: str(len(world.creatures)),
}


class Panel[T]:
    """
    Semi-transparent box with a title, and one line of text per row.

    :param title: Text shown on the first line.
    :param rows: Label of each row, with the function giving its value.
    :param left: Left side of the panel, in screen coordinates.
    :param top: Top side of the panel, in screen coordinates.
    """

    def __init__(
        self,
        title: str,
        rows: dict[str, Callable[[T], str]],
        left: float,
        top: float,
    ) -> None:
        self._batch = Batch()
        self._text_group = Group(order=1)
        self._left = left + PANEL_PADDING
        self._right = left + PANEL_WIDTH - PANEL_PADDING
        self._top = top - PANEL_PADDING

        height = (len(rows) + 1) * PANEL_LINE_HEIGHT + 2 * PANEL_PADDING
        self._background = Rectangle(
            x=left,
            y=top - height,
            width=PANEL_WIDTH,
            height=height,
            color=PANEL_COLOR,
            batch=self._batch,
            group=Group(order=0),
        )
        self._labels = [self._add_label(title, line=0, bold=True)]
        self._values: list[tuple[Label, Callable[[T], str]]] = []
        for line, (name, get_value) in enumerate(rows.items(), start=1):
            self._labels.append(self._add_label(name, line=line))
            value = self._add_label("", line=line, align_right=True)
            self._values.append((value, get_value))

    def _add_label(
        self,
        text: str,
        *,
        line: int,
        align_right: bool = False,
        bold: bool = False,
    ) -> Label:
        """
        Adds a text to the panel.

        :param text: Text to show.
        :param line: Line to write on, 0 being the title.
        :param align_right: Write against the right side, instead of the left one.
        :param bold: Write in bold.
        :return: The label, to change its text later.
        """
        return Label(
            text,
            x=self._right if align_right else self._left,
            y=self._top - line * PANEL_LINE_HEIGHT,
            anchor_x="right" if align_right else "left",
            anchor_y="top",
            font_size=PANEL_FONT_SIZE,
            weight="bold" if bold else "normal",
            batch=self._batch,
            group=self._text_group,
        )

    def draw(self, subject: T) -> None:
        """
        Refreshes the values, then draws the panel.

        :param subject: What the panel describes, passed to each row's function.
        """
        for label, get_value in self._values:
            text = get_value(subject)
            # Changing a label's text is slow, even if it is the same text
            if label.text != text:
                label.text = text
        self._batch.draw()


class Hud:
    """
    Overlay drawn on top of the world. Expects the view to be in screen space.

    :param window_size: Size of the window, to anchor the panels to its corners.
    :param world: World described by the world panel.
    :param camera: Used to find where things of the world are on the screen.
    """

    def __init__(self, window_size: Vec2, world: World, camera: Camera) -> None:
        self.world = world
        self.camera = camera
        self.show_world_panel: bool = True
        top = window_size.y - PANEL_MARGIN
        self.creature_panel = Panel(
            "Creature",
            CREATURE_ROWS,
            left=PANEL_MARGIN,
            top=top,
        )
        self.world_panel = Panel(
            "World",
            WORLD_ROWS,
            left=window_size.x - PANEL_MARGIN - PANEL_WIDTH,
            top=top,
        )

    def toggle_world_panel(self) -> None:
        """
        Shows the world panel, or hides it if it is shown.
        """
        self.show_world_panel = not self.show_world_panel

    def draw(self, selected: Creature | None) -> None:
        """
        Draws the whole overlay.

        :param selected: Creature to describe, or None to hide everything about it.
        """
        if selected is not None:
            self._draw_destination(selected)
            self.creature_panel.draw(selected)
        if self.show_world_panel:
            self.world_panel.draw(self.world)

    def _draw_destination(self, creature: Creature) -> None:
        """
        Draws a line from a creature to its destination, if it has one.

        :param creature: Creature to draw the line for.
        """
        if creature.destination is None:
            return
        start = self.camera.to_screen(creature.location)
        end = self.camera.to_screen(creature.destination)
        Line(start.x, start.y, end.x, end.y).draw()
