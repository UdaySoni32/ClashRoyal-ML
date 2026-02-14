
import numpy as np

from clash_royale_env.agents.random_agent import RandomAgent
from clash_royale_env.agents.scripted_agent import LaneSpamAgent

def test_random_agent():
    agent = RandomAgent()
    # Mock Obs
    obs = {
        'global': np.array([5.0, 0.5], dtype=np.float32),
        'hand': np.zeros((4, 3), dtype=np.float32),
        'units': np.zeros((64, 7), dtype=np.float32)
    }
    
    action = agent.act(obs)
    assert len(action) == 3
    assert 0 <= action[0] <= 4 # Card or No-Op
    assert 0 <= action[1] <= 18 # X
    assert 0 <= action[2] <= 32 # Y

def test_lanespam_agent():
    agent = LaneSpamAgent(player_id=0, lane='left')
    
    # OBS: Elixir = 10 (Full), Hand has items
    obs = {
        'global': np.array([10.0, 0.0], dtype=np.float32),
        'hand': np.zeros((4, 3), dtype=np.float32)
    }
    # Mock Hand: [CardID, Cost, Type]
    # Card 0: Cost 3
    obs['hand'][0] = [1, 3.0, 0]
    # Card 1: Cost 2
    obs['hand'][1] = [2, 2.0, 0]
    
    action = agent.act(obs)
    # Should play card 1 (Cost 2, cheapest)
    assert action[0] == 1
    # Check coords (Left lane bridge for P0 ~ X=3, Y=10)
    assert action[1] == 3
    assert action[2] == 10
    
    # Test Insufficient Elixir
    obs['global'][0] = 1.0 # Elixir 1.0
    action = agent.act(obs)
    assert action[0] == 4 # No-Op

if __name__ == "__main__":
    try:
        test_random_agent()
        test_lanespam_agent()
        print("All agent tests passed!")
    except Exception as e:
        print(f"Agent test failed: {e}")
        exit(1)
