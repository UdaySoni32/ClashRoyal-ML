
from clash_royale_env.envs.core import ClashCoreEnv
from clash_royale_env.unit import Unit
from clash_royale_env.tower import Tower
import time

def main():
    print("Initializing Clash Royale Core Engine - Combat Demo")
    env = ClashCoreEnv()
    state = env.reset()
    
    # Setup Scenario: P1 Knight vs P2 Giant (Giant ignores Knight, Knight attacks Giant)
    # Knight: HP 1000, Dmg 50, Speed 5, Range 1
    # Giant: HP 2000, Dmg 50, Speed 3, Range 1, Target Building
    
    knight = Unit(id=100, x=5.0, y=5.0, team=0, hp=1000, damage=50, 
                  hit_speed=1.0, range_val=1.0, speed=5.0, target_type='ground')
                  
    giant = Unit(id=200, x=5.0, y=10.0, team=1, hp=2000, damage=50, 
                 hit_speed=1.5, range_val=1.0, speed=3.0, target_type='building')
                 
    # Giant will ignore Knight and walk towards P1 Tower? No, P1 Tower is at (X, 7). 
    # Let's say P1 Tower at (3,7). Giant at (5,10). Dist to tower (2^2+3^2)^0.5 ~ 3.6.
    # Giant will walk to tower. Knight will chase Giant.
    
    p1_tower = Tower(id=1, x=3.0, y=7.0, team=0, hp=3000, damage=100, hit_speed=1.0, range_val=7.5, type_str='princess')
    
    state.add_entity(knight)
    state.add_entity(giant)
    state.add_entity(p1_tower)
    
    print("Running combat simulation...")
    
    for step in range(200): # 10 seconds
        state, _, _, _ = env.step()
        
        if step % 20 == 0:
            k_alive = knight.id in state.entities
            g_alive = giant.id in state.entities
            
            k_hp = knight.hp if k_alive else 0
            g_hp = giant.hp if g_alive else 0
            
            print(f"Step {step}: Knight({k_hp:.0f}) @ {knight.y:.1f} | Giant({g_hp:.0f}) @ {giant.y:.1f}")
            
            if not k_alive and not g_alive:
                break

    print("Demo complete.")

if __name__ == "__main__":
    main()
