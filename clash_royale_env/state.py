from typing import List, Dict
from .player import Player
from .entity import Entity

class GameState:
    def __init__(self):
        self.tick = 0
        self.entities: Dict[int, Entity] = {}
        self.players: List[Player] = [Player(0), Player(1)]
        self.next_entity_id = 0

    def add_entity(self, entity: Entity):
        entity.id = self.next_entity_id
        self.entities[self.next_entity_id] = entity
        self.next_entity_id += 1

    def remove_entity(self, entity_id: int):
        if entity_id in self.entities:
            del self.entities[entity_id]

    def get_entity(self, entity_id: int) -> Entity:
        return self.entities.get(entity_id)

    def get_entities_by_team(self, team: int) -> List[Entity]:
        return [e for e in self.entities.values() if e.team == team]

    def get_towers(self, team: int) -> List[Entity]:
        from .tower import Tower
        return [e for e in self.entities.values() if e.team == team and isinstance(e, Tower)]

    def __repr__(self):
        return f"GameState(tick={self.tick}, entities={len(self.entities)})"
