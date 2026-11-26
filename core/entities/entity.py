"""
Entity -- the one shape every game object conforms to.

An entity exists in WORLD SPACE: world_x / world_y are its top-left
position on the full map, and draw_w / draw_h are its size. It knows
nothing about the camera (screen = world - camera happens in draw()) and
nothing about sprites -- visuals belong to the subclasses:

    Player / Enemy -> an Animator built from a {direction: Surface} dict
    Missile        -> one fixed Surface
    Stone          -> nothing (an invisible Tiled rectangle)

Everything that lives in the world inherits from Entity, so EntityManager
and the collision system can treat them all the same way.
"""
import pygame


class Entity:
    def __init__(self, entity_id, world_x: float, world_y: float, draw_w: int, draw_h: int):
        self.id      = entity_id
        self.world_x = float(world_x)
        self.world_y = float(world_y)
        self.draw_w  = draw_w
        self.draw_h  = draw_h
        self.alive   = True   # EntityManager.purge_dead() sweeps these out after update()

    def from_dict(self, id, world_x: float, world_y: float, frames: dict[str, pygame.Surface]):
        # TODO: add: attack frequency,
        '''
        super().id = id
        super().world_x = float(world_x)
        super().world_y = float(world_y)
        '''

        super().__init__(id, world_x, world_y, frames)

        self.frames = frames
        self.direction_index = 0
        self.direction = ENEMY_PATH[self.direction_index]
        self.movement_pattern = MovementPatternName.PATROL
        self.scale = ENEMY_SCALE
        self.draw_w = SPRITE_W * self.scale
        self.draw_h = SPRITE_H * self.scale

    def kill(self) -> None:
        """
        Mark for removal. Actual removal happens later, in
        EntityManager.purge_dead() -- never mid-iteration. Removing an
        item from a list while looping over that same list skips the
        element right after the one you removed.
        """
        self.alive = False

    def update(self, dt: float, map_w: int, map_h: int) -> None:
        raise NotImplementedError

    def draw(self, surface: pygame.Surface, camera) -> None:
        raise NotImplementedError

    def get_hitbox(self) -> pygame.Rect:
        """Hitbox in WORLD space, so collision stays correct wherever the camera looks."""
        return pygame.Rect(int(self.world_x), int(self.world_y), self.draw_w, self.draw_h)
