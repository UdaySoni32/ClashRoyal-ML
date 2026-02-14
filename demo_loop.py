
from clash_royale_env.envs.core import ClashCoreEnv
from clash_royale_env.unit import Unit
from clash_royale_env.tower import Tower
import time

def main():
    print("Initializing Clash Royale Core Engine - Spatial Demo")
    env = ClashCoreEnv()
    state = env.reset()
    
    # Setup Scenario
    # P1 Knight at bottom left, moving to P2 Left Tower
    knight = Unit(id=100, x=3.0, y=5.0, team=0, hp=1000, damage=100, 
                  hit_speed=1.2, range_val=1.0, speed=4.0, target_type='ground')
    
    # P2 Tower it Top Left
    tower = Tower(id=200, x=3.0, y=24.0, team=1, hp=2000, damage=100, 
                  hit_speed=0.8, range_val=7.5, type_str='princess')
                  
    state.add_entity(knight)
    state.add_entity(tower)
    
    print(f"Spawned Knight at ({knight.x}, {knight.y})")
    print(f"Target Tower at ({tower.x}, {tower.y})")
    print("River is at y=16.0. Bridge is at x=3.5.")
    
    start_time = time.time()
    steps = 0
    done = False
    
    # Run for 100 ticks (5 seconds). Speed 4.0 -> should move ~20 tiles total.
    # Distance to river ~11. Distance to bridge center ~11.
    
    print("Running simulation loop...")
    while steps < 100:
        state, reward, done, info = env.step()
        steps += 1
        
        if steps % 10 == 0:
            print(f"Step {steps} (T={steps*0.05:.2f}s): Knight at ({knight.x:.2f}, {knight.y:.2f})")
            
            # Simple visualization of crossing
            if 15.0 < knight.y < 17.0:
                print("   --- CROSSING RIVER ---")

    print("Demo complete.")

if __name__ == "__main__":
    main()
