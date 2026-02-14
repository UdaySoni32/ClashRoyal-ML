from typing import List, Tuple
from .card import Card, CARD_REGISTRY
from .unit import Unit

class Player:
    def __init__(self, team_id: int):
        self.team_id = team_id
        self.elixir = 5.0
        # Fixed deck for now: 2x Knight, 2x Archers, 2x Giant, 2x Minions
        deck_keys = ['knight', 'archers', 'giant', 'minions'] * 2
        self.deck = [CARD_REGISTRY[k] for k in deck_keys]
        self.hand = []
        self.queue = []
        
    def reset(self, rng):
        """
        Resets player state and shuffles deck using provided RNG.
        """
        self.elixir = 5.0
        # Shuffle deck
        import random
        # Create a copy of deck to shuffle
        shuffled_deck = self.deck[:]
        rng.shuffle(shuffled_deck)
        
        self.hand = shuffled_deck[:4]
        self.queue = shuffled_deck[4:]
        
    def play_card(self, card_index: int, x: float, y: float, state) -> bool:
        """
        Attempts to play a card from hand at index `card_index` (0-3).
        Returns True if successful, False otherwise.
        """
        if not (0 <= card_index < len(self.hand)):
            return False
            
        card = self.hand[card_index]
        
        # 1. Check Elixir
        if self.elixir < card.elixir_cost:
            return False
            
        # 2. Check placement validity
        from .consts import GRID_WIDTH, GRID_HEIGHT
        if not (0 <= x <= GRID_WIDTH and 0 <= y <= GRID_HEIGHT):
            return False
            
        # Check Spawn Zones
        # Units/Buildings must be spawned on own side.
        # Spells can be anywhere (not implemented yet, but for future).
        # We only have units currently.
        if card.type == 'unit':
            if self.team_id == 0:
                # P1 (Bottom): y in [0, 14] roughly. River center ~16. 
                # Let's be generous: y <= 15.
                if y > 15: return False
            else:
                # P2 (Top): y in [17, 32].
                if y < 17: return False

            
        # 3. Pay Elixir
        self.elixir -= card.elixir_cost
        
        # 4. Spawn Entity
        if card.type == 'unit':
            # Map speed: 60 -> 4.0 tiles/sec ? (from demo loop I used 4.0)
            # Spec says "Medium (60)". Let's map arbitrary speed to tiles/sec.
            # Say 60 -> 4.0. 45 -> 3.0. 90 -> 6.0.
            # speed_tiles = speed_val / 15.0
            
            stats = card.entity_data
            
            # Create Unit
            # Need a new ID
            state.next_entity_id += 1 # Pre-increment or post? GameState uses post.
            # But wait, GameState.add_entity does the ID assignment.
            # So just create object with dummy ID.
            
            # Speed handling
            raw_speed = stats.get('speed', 60.0)
            tiles_speed = raw_speed / 15.0
            
            u = Unit(
                id=-1, # Assigned by add_entity
                x=x, y=y,
                team=self.team_id,
                hp=stats['hp'],
                damage=stats['damage'],
                hit_speed=stats['hit_speed'],
                range_val=stats['range_val'],
                speed=tiles_speed,
                target_type=stats['target_type']
            )
            state.add_entity(u)
            
            # TODO: Handle multi-unit spawn (Archers x2, Minions x3)
            # For Phase 5, we just spawn 1.
            
        # 5. Cycle Card
        # Remove used card
        self.hand.pop(card_index)
        
        # Add next from queue
        if self.queue:
            next_card = self.queue.pop(0)
            self.hand.append(next_card)
            
        # Put used card at back of queue
        self.queue.append(card)
        
        return True

    def __repr__(self):
        return f"Player(team={self.team_id}, elixir={self.elixir:.2f}, hand={[c.name for c in self.hand]})"
