"""
ResourceLoader -- the ONE place that touches the filesystem for images.

Before: GraphicLoader (in the main M151_Engine gameplay/graphics folder)
loaded and cut sprite sheets, but every prototype still repeated the
"load a fresh copy of this image" call by hand and there was no cache.
Now: load once, cache forever, and hand out already-cut, already-scaled
Surfaces to anyone who asks -- Player, Enemy, and Missile all go through
this one class.
"""
import pygame

from config import config


class ResourceLoader:
    def __init__(self):
        self._image_cache: dict[str, pygame.Surface] = {}
        
    def load_directional_frames(self, sheet_path, coord_map: dict, scale: int) -> dict:
        """
        High-level convenience: load a sheet, slice it by coord_map, and
        scale every resulting frame up by `scale`. Returns {direction:
        Surface}, ready to hand straight to an Animator.
        """
        sheet : pygame.Surface = self.load_image(sheet_path, convert_alpha=True)
        frames : dict = self._slice_sheet(sheet, coord_map)
        size : tuple  = (config.SPRITE_W * scale, config.SPRITE_H * scale)
        return {direction: pygame.transform.scale(frame, size) for direction, frame in frames.items()}


    def load_image(self, path, colorkey=None, convert_alpha: bool = False) -> pygame.Surface:
        """Load an image file as a display-ready Surface, caching it by path.

        The first call for a given path reads the file and converts it to the
        display's pixel format. Later calls for the same path return the
        cached Surface without touching the disk.

        Args:
            path: Location of the image file. A ``str`` or ``pathlib.Path``.
            colorkey: RGB color to treat as transparent, e.g. ``(32, 200, 248)``.
                ``None`` (the default) makes no color transparent.
            convert_alpha: If True, keep the image's per-pixel transparency
                (``convert_alpha()``). If False, use the faster opaque
                ``convert()``.

        Returns:
            The loaded Surface. It is shared with the cache, so copy it
            before modifying it.

        Raises:
            pygame.error: If the file is missing or is not a readable image.

        Note:
            The cache key is only ``path``. If the file was already loaded,
            ``colorkey`` and ``convert_alpha`` are ignored and the original
            Surface is returned.

        Example:
            >>> background = loader.load_image(config.MAP_IMAGE)
            >>> sheet = loader.load_image(config.CHAR_SHEET, convert_alpha=True)
        """
        key = str(path)
        if key not in self._image_cache:
            surface = pygame.image.load(key)
            surface = surface.convert_alpha() if convert_alpha else surface.convert()
            if colorkey is not None:
                surface.set_colorkey(colorkey)
            self._image_cache[key] = surface
        return self._image_cache[key]



    def _cell_position(self, col: int, row: int) -> tuple[int, int]:
        """
        Pixel (x, y) of a sheet cell's top-left corner, given its
        0-indexed (col, row). See config.py for the sheet layout.

        Provided colomn and row number of the required cell, this method will return the top left coordinate of the cell
        Note:
             A cell is the grid slot on the sheet, and a sprite is the picture that sits in it.
        """
        x = config.SHEET_COL_START_X + col * config.SHEET_CELL_PITCH
        y = config.SHEET_ROW_START_Y + row * config.SHEET_CELL_PITCH
        return x, y

    def _slice_sheet(self, sheet: pygame.Surface, coord_map: dict) -> dict:
        """Cut {direction: (row, col)} out of `sheet` into {direction: Surface}."""
        frames : dict = {}
        for direction, (row, col) in coord_map.items():
            x, y = self._cell_position(col, row)
            cell : pygame.Surface = pygame.Surface((config.SPRITE_W, config.SPRITE_H))
            cell.blit(sheet, (0, 0), pygame.Rect(x, y, config.SPRITE_W, config.SPRITE_H))
            cell.set_colorkey(config.COLORKEY)   # set transparent color so the cell background color will be transparent
            frames[direction] = cell
        return frames