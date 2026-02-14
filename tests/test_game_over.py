
from clash_royale_env.envs.core import ClashCoreEnv
from clash_royale_env.tower import Tower

def test_king_kill_victory():
    print("Test 1: King Kill Victory")
    env = ClashCoreEnv()
    state = env.reset()
    
    # Verify we have 6 towers initially
    towers = [e for e in state.entities.values() if isinstance(e, Tower)]
    assert len(towers) == 6
    
    # Find P2 King
    p2_kings = [t for t in towers if t.team == 1 and t.type == 'king']
    assert len(p2_kings) == 1
    p2_king = p2_kings[0]
    
    # Kill P2 King
    p2_king.take_damage(9999)
    assert not p2_king.is_alive
    
    # Step
    state, reward, done, info = env.step()
    
    # Expect: P2 King removed, Game Over, P1 Wins (Reward 1.0)
    assert done == True
    assert reward == 1.0
    assert info['winner'] == 0
    assert p2_king.id not in state.entities
    print("PASS")

def test_time_limit_victory_towers():
    print("Test 2: Time Limit (3 min) with Tower Advantage")
    env = ClashCoreEnv()
    state = env.reset()
    
    # Destroy one P2 Princess
    p2_princesses = [t for t in state.entities.values() if isinstance(t, Tower) and t.team == 1 and t.type == 'princess']
    p2_princesses[0].take_damage(9999)
    env.step() # Process death
    
    # Step forward to 3600 ticks
    # We cheat by setting tick directly
    env.state.tick = 3599
    state, reward, done, info = env.step()
    
    # At tick 3600, P1 has 3 towers, P2 has 2 towers.
    # Expect: P1 Wins.
    assert done == True
    assert reward == 1.0
    assert info['winner'] == 0
    print("PASS")

def test_overtime_sudden_death():
    print("Test 3: Overtime Sudden Death")
    env = ClashCoreEnv()
    state = env.reset()
    
    # At 3600, equal towers (3 vs 3). Game continues.
    env.state.tick = 3599
    state, reward, done, info = env.step()
    
    assert done == False # Overtime!
    assert state.tick == 3600
    
    # Now at tick 4000 (Overtime). Destroy P1 Princess.
    p1_princesses = [t for t in state.entities.values() if isinstance(t, Tower) and t.team == 0 and t.type == 'princess']
    p1_princesses[0].take_damage(9999)
    
    state, reward, done, info = env.step()
    
    # Expect: Game Over immediately (Sudden Death). P2 has more towers (3 vs 2). P2 Wins.
    assert done == True
    assert reward == -1.0 # P1 lost
    assert info['winner'] == 1
    print("PASS")

if __name__ == "__main__":
    try:
        test_king_kill_victory()
        test_time_limit_victory_towers()
        test_overtime_sudden_death()
        print("All tests passed!")
    except AssertionError as e:
        print(f"Test failed: {e}")
        exit(1)
    except Exception as e:
        import traceback
        traceback.print_exc()
        exit(1)
