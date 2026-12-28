import os
from typing import Self

from pyglet.gl import (
    GL_CLAMP_TO_EDGE,
    GL_TEXTURE_WRAP_S,
    GL_TEXTURE_WRAP_T,
    glBindTexture,
    glTexParameteri,
)
from pyglet.image import ImageData, ImageGrid, load

from pylife.settings import settings


def center_image_anchor(image: ImageData) -> ImageData:
    """
    Centers image anchor in-place.

    :param image: Image to modify.
    :return: The supplied image, for convenience.
    """
    image.anchor_x = image.width // 2
    image.anchor_y = image.height // 2
    return image


def clamp_image_edges(image: ImageData) -> ImageData:
    """
    Stops the image's borders from blending with its opposite side when scaled,
    which shows as faint lines between tiles.
    Creates the image's texture, so set the anchor first.

    :param image: Image to modify.
    :return: The supplied image, for convenience.
    """
    # False positive, pylint thinks that pyglet's GL functions always raise
    # pylint: disable=unreachable
    texture = image.get_texture()
    glBindTexture(texture.target, texture.id)
    glTexParameteri(texture.target, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
    glTexParameteri(texture.target, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
    return image


class ImageLoader:
    """
    Loads images from a directory.

    :param image_dir: Path of the directory.
    """

    _shared: Self | None = None

    def __init__(self, image_dir: str) -> None:
        self._image_dir = image_dir

    @classmethod
    def shared(cls) -> Self:
        """
        Loader for the directory given in the settings, created on first use.

        :return: Always the same loader.
        """
        if cls._shared is None:
            cls._shared = cls(str(settings.path_images))
        return cls._shared

    def get_path(self, name: str) -> str:
        """
        Path of an image.

        :param name: File name of the image.
        :return: Path of the file, inside the loader's directory.
        """
        return os.path.join(self._image_dir, name)

    def load(self, name: str, *, center_anchor: bool = False) -> ImageData:
        """
        Loads a single image.

        :param name: File name of the image.
        :param center_anchor: Position the image by its center, not its bottom-left corner.
        :return: The image.
        """
        image = load(self.get_path(name)).get_image_data()
        return center_image_anchor(image) if center_anchor else image

    def load_many(self, *names: str, center_anchor: bool = False) -> list[ImageData]:
        """
        Loads several images, one per file.

        :param names: File names of the images.
        :param center_anchor: Position images by their center, not their bottom-left corner.
        :return: The images, in the same order as the names.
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
        Loads a sprite sheet, split into cells.

        :param name: File name of the sprite sheet.
        :param rows: Number of rows in the sheet.
        :param columns: Number of columns in the sheet.
        :param center_anchor: Position cells by their center, not their bottom-left corner.
        :return: The cells, bottom-left first, row by row.
        """
        grid = ImageGrid(self.load(name), rows=rows, columns=columns)
        images = [cell.get_image_data() for cell in grid]
        if center_anchor:
            for image in images:
                center_image_anchor(image)
        return images
