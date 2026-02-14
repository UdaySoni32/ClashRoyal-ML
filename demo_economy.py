
from clash_royale_env.envs.core import ClashCoreEnv
import time

def main():
    print("Initializing Clash Royale Economy Demo")
    env = ClashCoreEnv()
    state = env.reset()
    p1 = state.players[0]
    
    print(f"Initial Hand: {[c.name for c in p1.hand]}")
    
    # Simulation: Play a random card every 3 seconds (60 ticks)
    
    print("Running...")
    start_time = time.time()
    
    for step in range(300): # 15 seconds
        action_p1 = None
        
        # Every 60 ticks, play card at index 0 (if possible)
        if step % 60 == 0:
            # Play at (5, 5)
            action_p1 = (0, 5.0 * (step/60 + 1), 5.0) # Move X slightly just to separate info
            print(f"-- Trying to play {p1.hand[0].name} (Cost: {p1.hand[0].elixir_cost}) --")
            
        env.step(action_p1=action_p1)
        
        if step % 20 == 0: # Every 1 sec
            print(f"T={step*0.05:.1f}s | Elixir: {p1.elixir:.1f} | Hand: {[c.name for c in p1.hand]}")

    print("Demo complete.")

if __name__ == "__main__":
    main()
