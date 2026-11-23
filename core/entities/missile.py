"""
Missile -- a full Entity, so it plugs into EntityManager and the
collision system with no special-casing.

It holds ONE Surface (already scaled, already facing the right way). The
scene picks it from the shared {direction: Surface} dict, so every missile
fired in the same direction shares the same image -- nothing is copied or
rescaled per shot.
"""
import pygame

from core.entities.entity import Entity
from config import config

_DIAG = 0.707
_VELOCITY_BY_DIRECTION = {
    config.UP:         (0.0, -config.MISSILE_SPEED),
    config.DOWN:       (0.0,  config.MISSILE_SPEED),
    config.LEFT:       (-config.MISSILE_SPEED, 0.0),
    config.RIGHT:      ( config.MISSILE_SPEED, 0.0),
    config.UP_LEFT:    (-config.MISSILE_SPEED * _DIAG, -config.MISSILE_SPEED * _DIAG),
    config.UP_RIGHT:   ( config.MISSILE_SPEED * _DIAG, -config.MISSILE_SPEED * _DIAG),
    config.DOWN_LEFT:  (-config.MISSILE_SPEED * _DIAG,  config.MISSILE_SPEED * _DIAG),
    config.DOWN_RIGHT: ( config.MISSILE_SPEED * _DIAG,  config.MISSILE_SPEED * _DIAG),
}


class Missile(Entity):
    def __init__(self, entity_id, world_x: float, world_y: float, direction: str, image: pygame.Surface):
        size = config.SPRITE_W * config.MISSILE_SCALE
        super().__init__(entity_id, world_x, world_y, size, size)
        self.vx, self.vy = _VELOCITY_BY_DIRECTION[direction]
        self.image = image

    def update(self, dt: float, map_w: int, map_h: int) -> None:
        self.world_x += self.vx * dt
        self.world_y += self.vy * dt

        # Kill once fully off the MAP (not just the camera's current view).
        if (self.world_x + self.draw_w < 0 or self.world_x > map_w or
                self.world_y + self.draw_h < 0 or self.world_y > map_h):
            self.kill()

    def draw(self, surface: pygame.Surface, camera) -> None:
        screen_x, screen_y = camera.world_to_screen(self.world_x, self.world_y)
        surface.blit(self.image, (int(screen_x), int(screen_y)))
