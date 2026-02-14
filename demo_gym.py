
import gymnasium as gym
import time
import numpy as np
import clash_royale_env

def main():
    print("Initializing Gym Env...")
    env = gym.make('ClashRoyale-v0', render_mode='human')
    obs, info = env.reset()
    
    print("Running Random Agent Loop...")
    for _ in range(100):
        # Sample random action
        action = env.action_space.sample()
        
        # Override with meaningful actions occasionally
        # if np.random.rand() < 0.1:
        #    # Play card 0 at random location
        #    action = np.array([0, np.random.randint(0, 18), np.random.randint(0, 32)])
            
        obs, reward, terminated, truncated, info = env.step(action)
        
        if terminated or truncated:
            obs, info = env.reset()
            
        if _ % 20 == 0:
            env.render()
            
    print("Demo complete.")

if __name__ == "__main__":
    main()
