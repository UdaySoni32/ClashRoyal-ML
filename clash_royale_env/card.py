from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class Card:
    name: str
    elixir_cost: float
    type: str  # 'unit', 'spell', 'building'
    entity_data: Dict[str, Any] = field(default_factory=dict) # Stats for the entity

# Initial Card Registry
# Stats from spec.md
CARD_REGISTRY = {
    'knight': Card(
        name='Knight',
        elixir_cost=3.0,
        type='unit',
        entity_data={
            'hp': 1380, 'damage': 167, 'hit_speed': 1.2,
            'range_val': 1.2, 'speed': 60.0, 'target_type': 'ground' # 60 speed ~ Medium
        }
    ),
    'archers': Card(
        name='Archers',
        elixir_cost=3.0,
        type='unit', # Technically spawns 2, but for Phase 5 we can spawn 1 or implement multi-spawn later
        entity_data={
            'hp': 252, 'damage': 86, 'hit_speed': 0.9,
            'range_val': 5.0, 'speed': 60.0, 'target_type': 'any'
        }
    ),
    'giant': Card(
        name='Giant',
        elixir_cost=5.0,
        type='unit',
        entity_data={
            'hp': 3275, 'damage': 211, 'hit_speed': 1.5,
            'range_val': 1.2, 'speed': 45.0, 'target_type': 'building' # 45 speed ~ Slow
        }
    ),
    'minions': Card(
        name='Minions',
        elixir_cost=3.0,
        type='unit', # Spawns 3 normally
        entity_data={
            'hp': 190, 'damage': 84, 'hit_speed': 1.0,
            'range_val': 1.6, 'speed': 90.0, 'target_type': 'any' # 90 speed ~ Fast. Transport=Air implied?
        }
    ),
    # Fireball is a spell, need Spell handling in future. For now, maybe just a placeholder.
}
