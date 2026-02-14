
class BaseAgent:
    def __init__(self, player_id=0):
        self.player_id = player_id

    def act(self, obs):
        """
        Returns an action tuple (card_index, x, y).
        card_index: 0-3 (Play Card), 4 (No-Op)
        x: 0-17
        y: 0-31
        """
        raise NotImplementedError
    
    def reset(self):
        pass
