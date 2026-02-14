
import gymnasium as gym
import numpy as np
import clash_royale_env
from clash_royale_env.envs.gym_env import ClashRoyaleEnv

def test_gym_reset():
    print("Test 1: Gym Reset")
    env = ClashRoyaleEnv()
    obs, info = env.reset(seed=42)
    
    # Check Observation Keys
    assert "global" in obs
    assert "hand" in obs
    assert "units" in obs
    
    # Check Shapes
    assert obs["global"].shape == (2,)
    assert obs["hand"].shape == (4, 3)
    assert obs["units"].shape == (64, 7)
    
    print("Reset OK. Obs shapes correct.")

def test_gym_step():
    print("Test 2: Gym Step")
    env = ClashRoyaleEnv()
    env.reset()
    
    # Action: MultiDiscrete([5, 18, 32])
    # [Card=0, X=5, Y=5]
    action = np.array([0, 5, 5])
    
    obs, reward, terminated, truncated, info = env.step(action)
    
    # Check bounds
    assert isinstance(reward, float)
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)
    assert isinstance(info, dict)
    
    print("Step OK.")

def test_gym_registration():
    print("Test 3: Gym Registration")
    try:
        env = gym.make('ClashRoyale-v0')
        env.reset()
        print("Registration OK.")
    except Exception as e:
        print(f"Registration Failed: {e}")
        raise e

if __name__ == "__main__":
    try:
        test_gym_reset()
        test_gym_step()
        test_gym_registration()
        print("All tests passed!")
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
