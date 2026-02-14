
import numpy as np
from .base import BaseAgent

class LaneSpamAgent(BaseAgent):
    """
    Spams units in a specific lane (Left=3.5, Right=14.5) at the bridge.
    """
    def __init__(self, player_id=0, lane='left'):
        super().__init__(player_id)
        self.lane = lane
        # Bridge Y for P1 is roughly 15. P2 is inverted logic usually, but here inputs are absolute.
        # If Player 0 (Bottom): Bridge Y ~ 14.
        # If Player 1 (Top): Bridge Y ~ 18.
        
        if self.player_id == 0:
            self.target_y = 10 # Slightly behind bridge
            self.target_x = 3 if lane == 'left' else 14
        else:
            self.target_y = 22 # Slightly behind bridge (Top side)
            self.target_x = 3 if lane == 'left' else 14 # Same X for left/right relative to screen?
            # Spec: P2 Left Princess at (3, 24). So Left is X=3.
            
    def act(self, obs):
        # Obs is dict.
        # We need to know our elixir.
        # Obs['global'] = [elixir, time]
        # P1 sees their own elixir.
        # But wait, gym env assumes single agent P1?
        # If we use this for P2, we need P2's observation.
        # The Gym Env currently only returns P1 observation.
        # For self-play or evaluation, we might need a way to get P2 state OR 
        # just assume we have access to the GameState object if running inside loop.
        
        # NOTE: For phase 9 default implementation, we assume we are wrapping the Gym 'act' 
        # which takes the Gym Obs.
        
        elixir = obs['global'][0]
        hand = obs['hand'] # (4, 3) -> [id, cost, type]
        
        # Find cheapest card
        best_card_idx = -1
        min_cost = 99
        
        for i in range(4):
            card_id = hand[i][0]
            cost = hand[i][1]
            if card_id > 0 and cost < min_cost:
                min_cost = cost
                best_card_idx = i
                
        # If we have enough elixir + buffer, play it
        if best_card_idx != -1 and elixir >= min_cost:
             return (best_card_idx, self.target_x, self.target_y)
             
        return (4, 0, 0) # No-Op
