
import numpy as np
from .base import BaseAgent

class RandomAgent(BaseAgent):
    def act(self, obs):
        # Action Space: MultiDiscrete([5, 18, 32])
        # 0: Card (0-4)
        # 1: X (0-17)
        # 2: Y (0-31)
        
        card_idx = np.random.randint(0, 5)
        x = np.random.randint(0, 18)
        y = np.random.randint(0, 32)
        
        return (card_idx, x, y)
