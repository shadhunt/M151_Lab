"""
EntityManager -- a single registry for every Entity in the game,
organized into named groups ("player", "enemies", "missiles", ...).

This is the piece that was MISSING from every earlier M151_Engine
prototype. Without it, main-with_enemy.py used self.enemy (one hardcoded
slot) and main-with_spawner.py used self.enemies (a bare list), and each
prototype re-wrote its own update/draw/cleanup loop by hand. With
EntityManager, a Scene gets ONE update loop and ONE draw loop that work
no matter how many groups or entities exist.
"""
import pygame
from core.entities.entity import Entity

class EntityManager:
    def __init__(self):
        self._groups: dict[str, list] = {} 


    def group(self, group: str) -> list:
        """The live list for one group -- e.g. for collision checks."""
        return self._groups.get(group, [])
    
    def add(self, entity : Entity, group_name: str = "default"):
        """Register an entity under `group` and return it (handy for
        one-line `self.player = self.entities.add(Player(...), "player")`)."""
        # setdefault is a dict method that means "get this key's value, and if the key isn't there, create it first." The line in add is a compact version of this:

        # self._groups.setdefault(group, []).append(entity)

        # What setdefault(key, default) does

        # 1. If key is already in the dict, it returns the existing value and changes nothing.
        # 2. If key is missing, it stores default under that key and returns it.

        # Either way you get back the value that's now stored under that key.

        # The same line, written out

        # if group not in self._groups:
        #     self._groups[group] = []          # first time we see this group: make an empty list
        # self._groups[group].append(entity)    # then add the entity to that list

        # setdefault does the if-check and the assignment in one call, and .append(entity) runs on the list it returns
        self._groups.setdefault(group_name, []).append(entity)
        print(f"EntityManager: added {entity.id} to group '{group_name}'")
        return entity


    def update(self, dt: float, map_w: int, map_h: int) -> None:
        """Update every living entity in every group, once per frame.

        Call this from the scene's ``update`` method, not from the game loop:
        ``Game`` only knows about the scene, not about ``EntityManager``.
        Entities marked dead (``alive == False``) are skipped; they are
        removed later by ``purge_dead()``.

        Args:
            dt: Seconds elapsed since the previous frame.
            map_w: Map width in world pixels, used to clamp movement.
            map_h: Map height in world pixels, used to clamp movement.
        """
        for entities in self._groups.values():
            for entity in entities:
                if entity.alive:
                    entity.update(dt, map_w, map_h)

    def draw(self, surface: pygame.Surface, camera, draw_order: list[str] | None = None) -> None:
        """Draw every living entity, group by group.

        Groups are drawn in ``draw_order``, so later groups appear on top of
        earlier ones (list "enemies" before "player" and the player renders
        above them). Groups not listed are drawn afterward, in the order they
        were first added. With ``draw_order=None``, all groups are drawn in
        insertion order. Dead entities are skipped.

        Args:
            surface: The surface to draw onto, normally the screen.
            camera: Passed to each entity so it can convert its world position
                to screen coordinates.
            draw_order: Group names from back to front, or ``None``.  
        """
        order = draw_order or list(self._groups.keys())
        for group in order:
            for entity in self._groups.get(group, []):
                if entity.alive:
                    entity.draw(surface, camera)

    def purge_dead(self) -> None:
        """
        Remove every entity with alive == False. Runs ONCE per frame,
        after update() and after collision checks -- never during a loop
        over the group itself (see Entity.kill() for why).
        """
        for group, entities in self._groups.items():
            self._groups[group] = [e for e in entities if e.alive]

    def count(self, group: str | None = None) -> int:
        if group is not None:
            return len(self._groups.get(group, []))
        return sum(len(v) for v in self._groups.values())
