import os
from typing import Self

from pyglet.image import ImageData, ImageGrid, load

from pylife.settings import settings


def center_image_anchor(image: ImageData) -> ImageData:
    """
    Centers image anchor in-place. Returns supplied image for convenience.
    """
    image.anchor_x = image.width // 2
    image.anchor_y = image.height // 2
    return image


class ImageLoader:

    _shared: Self | None = None

    def __init__(self, image_dir: str) -> None:
        self._image_dir = image_dir

    @classmethod
    def shared(cls) -> Self:
        # TODO : path from settings
        # TODO : make thread safe?
        if cls._shared is None:
            cls._shared = cls(settings.path_images)
        return cls._shared

    def get_path(self, name: str) -> str:
        return os.path.join(self._image_dir, name)

    def load(self, name: str, *, center_anchor: bool = False) -> ImageData:
        """
        Loads a single image.
        """
        image = load(self.get_path(name)).get_image_data()
        return center_image_anchor(image) if center_anchor else image

    def load_many(self, *names: str, center_anchor: bool = False) -> list[ImageData]:
        """
        Loads several images, one per file.
        """
        return [self.load(name, center_anchor=center_anchor) for name in names]

    def load_grid(
        self,
        name: str,
        *,
        rows: int = 1,
        columns: int = 1,
        center_anchor: bool = False,
    ) -> list[ImageData]:
        """
        Loads a sprite sheet, split into cells (bottom-left first, row by row).
        """
        grid = ImageGrid(self.load(name), rows=rows, columns=columns)
        images = [cell.get_image_data() for cell in grid]
        if center_anchor:
            for image in images:
                center_image_anchor(image)
        return images
