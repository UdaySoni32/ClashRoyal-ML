
from clash_royale_env.envs.core import ClashCoreEnv
from clash_royale_env.unit import Unit
from clash_royale_env.tower import Tower

def test_combat_damage():
    env = ClashCoreEnv()
    state = env.reset()
    
    # Spawn two units next to each other
    # P1 Knight vs P2 Knight
    u1 = Unit(id=1, x=5.0, y=5.0, team=0, hp=100, damage=10, hit_speed=1.0, range_val=1.0, speed=0.0, target_type='ground')
    u2 = Unit(id=2, x=5.0, y=6.0, team=1, hp=100, damage=10, hit_speed=1.0, range_val=1.0, speed=0.0, target_type='ground')
    
    state.add_entity(u1)
    state.add_entity(u2)
    
    # Distance is 1.0 (range=1.0) -> Should attack immediately
    # Tick 1: Both attacks land? (Assuming cooldown starts at 0)
    # Actually code sets cooldown=hit_speed AFTER attack.
    # Initial cooldown is 0. So first tick -> Attack!
    
    env.step() # Tick 1
    
    # Both should have taken 10 damage
    assert u1.hp == 90
    assert u2.hp == 90
    
    # Tick 2: Cooldown is active (~0.95s). No damage.
    env.step()
    assert u1.hp == 90
    
    print("test_combat_damage: PASS")

def test_death_removal():
    env = ClashCoreEnv()
    state = env.reset()
    
    # Unit with 10 HP taking 10 damage
    u1 = Unit(id=1, x=5.0, y=5.0, team=0, hp=10, damage=10, hit_speed=1.0, range_val=1.0, speed=0.0, target_type='ground')
    u2 = Unit(id=2, x=5.0, y=6.0, team=1, hp=100, damage=10, hit_speed=1.0, range_val=1.0, speed=0.0, target_type='ground')
    
    state.add_entity(u1)
    state.add_entity(u2)
    
    # Note: add_entity overwrites IDs. u1 gets 0, u2 gets 1.
    # We should use u1.id and u2.id
    
    env.step() # u2 hits u1. u1 HP -> 0.
    
    # u1 should be gone from state
    assert u1.id not in state.entities, f"Entity {u1.id} (u1) should be dead but is in state: {state.entities}"
    assert u2.id in state.entities, f"Entity {u2.id} (u2) should be alive"
    
    print("test_death_removal: PASS")

if __name__ == "__main__":
    try:
        test_combat_damage()
        test_death_removal()
        print("All tests passed!")
    except AssertionError as e:
        print(f"Test failed: {e}")
        exit(1)
    except Exception as e:
        import traceback
        traceback.print_exc()
        exit(1)
