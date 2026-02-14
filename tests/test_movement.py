
from clash_royale_env.envs.core import ClashCoreEnv
from clash_royale_env.unit import Unit
from clash_royale_env.tower import Tower
from clash_royale_env.consts import BRIDGE_LEFT_X, BRIDGE_RIGHT_X, RIVER_Y

def test_straight_line_movement():
    env = ClashCoreEnv()
    state = env.reset()
    
    # Spawn a Flyer (Minion) at (5, 5) for Team 0
    # Target is enemy tower at (3, 24) (Team 1)
    # Flyer should ignore bridge and fly straight to (3, 24)
    
    flyer = Unit(id=1, x=5.0, y=5.0, team=0, hp=100, damage=10, hit_speed=1.0, range_val=1.0, speed=5.0, target_type='air')
    target_tower = Tower(id=2, x=3.0, y=24.0, team=1, hp=1000, damage=10, hit_speed=1.0, range_val=5.0, type_str='princess')
    
    state.add_entity(flyer)
    state.add_entity(target_tower)
    
    # Run 10 ticks (0.5 seconds). Speed 5.0 -> Should move 2.5 tiles.
    initial_dist = flyer.distance_to(target_tower)
    
    for _ in range(10):
        env.step()
        
    final_dist = flyer.distance_to(target_tower)
    
    # Should be closer
    assert final_dist < initial_dist
    
    # Check if moved roughly 2.5 distance (dt=0.05 * 10 = 0.5s * 5.0 speed = 2.5)
    # Dist change might be slightly less if it reached target, but here it's far away.
    dist_moved = initial_dist - final_dist
    assert abs(dist_moved - 2.5) < 0.1
    print("test_straight_line_movement: PASS")

def test_bridge_routing():
    env = ClashCoreEnv()
    state = env.reset()
    
    # Spawn a Ground Unit (Knight) at (5, 5) Team 0
    # Target is enemy tower at (14, 24) (Right lane)
    # To get to Right Lane tower, it might arguably pick Right Bridge? 
    # Let's put it on left side (3, 5) and target left tower (3, 24) first to check left bridge usage.
    
    knight = Unit(id=1, x=3.0, y=5.0, team=0, hp=1000, damage=10, hit_speed=1.0, range_val=1.0, speed=5.0, target_type='ground')
    target_tower = Tower(id=2, x=3.0, y=24.0, team=1, hp=1000, damage=10, hit_speed=1.0, range_val=5.0, type_str='princess')
    
    state.add_entity(knight)
    state.add_entity(target_tower)
    
    # Run simulation. RIVER is at 16.0. BRIDGE_LEFT is at 3.5.
    # Unit is at 3.0. Should move towards (3.5, 16.0).
    # Since x is close (3.0 vs 3.5), it should mostly move UP in Y.
    
    for _ in range(20): # 1 sec -> move 5.0 tiles.
        env.step()
        
    # Check if Y increased
    assert knight.y > 5.0
    
    # Critical: Check if it's moving towards bridge X (3.5)
    # At start x=3.0. It should drift towards 3.5.
    assert knight.x > 3.0 
    print("test_bridge_routing: PASS")

if __name__ == "__main__":
    try:
        test_straight_line_movement()
        test_bridge_routing()
        print("All tests passed!")
    except AssertionError as e:
        print(f"Test failed: {e}")
        exit(1)
    except Exception as e:
        import traceback
        traceback.print_exc()
        exit(1)
