
import gymnasium as gym
from gymnasium import spaces
import numpy as np

from .core import ClashCoreEnv
from ..consts import GRID_WIDTH, GRID_HEIGHT, MATCH_DURATION_TICKS, TICK_RATE

class ClashRoyaleEnv(gym.Env):
    metadata = {'render_modes': ['human', 'rgb_array'], 'render_fps': 20}

    def __init__(self, render_mode=None):
        super().__init__()
        self.render_mode = render_mode
        self.env = ClashCoreEnv()
        
        # Action Space
        # MultiDiscrete([5, 18, 32])
        # 0: Card Index (0-3) or No-Op (4)
        # 1: X (0-17)
        # 2: Y (0-31)
        self.action_space = spaces.MultiDiscrete([5, int(GRID_WIDTH), int(GRID_HEIGHT)])
        
        # Observation Space
        # We need to define bounds.
        # Global: [Elixir (0-10), Time (0-1)]
        # Hand: 4 cards x [CardID (0-255), Cost (0-10), Type (0-3)]
        # Units: 64 entities x [X, Y, HP, MaxHP, Team, Type, Alive]
        
        # For simplicity in this phase, let's use a Dict space
        self.observation_space = spaces.Dict({
            "global": spaces.Box(low=0, high=1, shape=(2,), dtype=np.float32),
            "hand": spaces.Box(low=0, high=255, shape=(4, 3), dtype=np.float32),
            "units": spaces.Box(low=0, high=5000, shape=(64, 7), dtype=np.float32) # HP can be high
        })
        
        # Mapping for Card Names to IDs
        self.card_map = {'knight': 1, 'archers': 2, 'giant': 3, 'minions': 4}
        
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.env.reset(seed=seed)
        
        observation = self._get_obs()
        info = {}
        return observation, info

    def step(self, action):
        # Action is [card_idx, x, y]
        card_idx, x, y = action
        
        # Convert to Core Action
        # Core expects (card_index, x, y) or None if card_idx=4 (No-Op)
        core_action_p1 = None
        if card_idx < 4:
            # Check validity is handled by core, but we pass integers/floats
            core_action_p1 = (int(card_idx), float(x), float(y))
            
        # P2 Action: For now, Random or Idle?
        # Let's make P2 do nothing for now (single agent training view)
        core_action_p2 = None
        
        state, reward, terminated, info = self.env.step(action_p1=core_action_p1, action_p2=core_action_p2)
        
        observation = self._get_obs()
        truncated = False # Time limit handled by terminated in core
        
        return observation, float(reward), terminated, truncated, info

    def _get_obs(self):
        # Construct observation from state
        p1 = self.env.state.players[0]
        
        # Global
        time_pct = self.env.state.tick / MATCH_DURATION_TICKS
        glob = np.array([p1.elixir, time_pct], dtype=np.float32)
        
        # Hand
        hand_obs = np.zeros((4, 3), dtype=np.float32)
        for i, card in enumerate(p1.hand):
            cid = self.card_map.get(card.name.lower(), 0)
            ctype = 0 if card.type == 'unit' else 1 # Simple mapping
            hand_obs[i] = [cid, card.elixir_cost, ctype]
            
        # Units
        # Map entities to fixed size array
        units_obs = np.zeros((64, 7), dtype=np.float32)
        entities = list(self.env.state.entities.values())
        # Sort by ID to be somewhat consistent?
        entities.sort(key=lambda e: e.id)
        
        for i, e in enumerate(entities):
            if i >= 64: break
            # [X, Y, HP, MaxHP, Team, Type, Alive]
            # Type: Need mapping. 1=Unit, 2=Tower? Or usage of e.type_str
            etype = 1
            if hasattr(e, 'type_str'): etype = 2 # Tower
            
            units_obs[i] = [
                e.x, e.y, e.hp, 
                getattr(e, 'max_hp', e.hp), # Unit might not have max_hp stored? Check Unit class.
                e.team, etype, 1.0
            ]
            
        return {
            "global": glob,
            "hand": hand_obs,
            "units": units_obs
        }

    def render(self):
        if self.render_mode == 'human':
            # Simple Text Render
            print(f"Tick: {self.env.state.tick}")
            print(f"P1 Elixir: {self.env.state.players[0].elixir:.1f}")
            print(f"Entities: {len(self.env.state.entities)}")
