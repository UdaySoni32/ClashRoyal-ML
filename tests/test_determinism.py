
from clash_royale_env.envs.core import ClashCoreEnv

def test_determinism_same_seed():
    print("Test 1: Determinism with Same Seed (42)")
    env = ClashCoreEnv()
    
    # Run 1
    state1 = env.reset(seed=42)
    p1_hand1 = [c.name for c in state1.players[0].hand]
    p2_hand1 = [c.name for c in state1.players[1].hand]
    
    # Run 2
    state2 = env.reset(seed=42)
    p1_hand2 = [c.name for c in state2.players[0].hand]
    p2_hand2 = [c.name for c in state2.players[1].hand]
    
    # Assert
    assert p1_hand1 == p1_hand2, f"P1 Hands differ: {p1_hand1} vs {p1_hand2}"
    assert p2_hand1 == p2_hand2, f"P2 Hands differ: {p2_hand1} vs {p2_hand2}"
    
    print("Hands match. Testing run execution equality...")
    
    # Verify execution path equality
    # We will step for 50 ticks and check final state
    for _ in range(50):
        env.step()
    
    # Store state signature
    final_tick1 = env.state.tick
    final_entities1 = len(env.state.entities)
    
    # Re-run from scratch
    env.reset(seed=42)
    for _ in range(50):
        env.step()
        
    assert env.state.tick == final_tick1
    assert len(env.state.entities) == final_entities1
    
    print("PASS")

def test_determinism_diff_seed():
    print("Test 2: Variance with Different Seeds (42 vs 999)")
    env = ClashCoreEnv()
    
    # Run 1 (Seed 42)
    state1 = env.reset(seed=42)
    p1_hand1 = [c.name for c in state1.players[0].hand]
    
    # Run 2 (Seed 999)
    state2 = env.reset(seed=999)
    p1_hand2 = [c.name for c in state2.players[0].hand]
    
    # Note: It's possible for random shuffle to produce same result, but unlikely for 8 items.
    # Probability (4! * 4!) / 8! is low.
    
    # However, if it fails, we might just be unlucky.
    # Let's check Deck equality, which is 8 items.
    
    # Actually, Player.reset() shuffles deck then splits.
    # We can check hands.
    
    # To reduce flake, if they happen to be same, try another seed.
    if p1_hand1 == p1_hand2:
        print("Coincidence? Trying seed 123...")
        state3 = env.reset(seed=123)
        p1_hand3 = [c.name for c in state3.players[0].hand]
        assert p1_hand1 != p1_hand3, "Seeding seems to have no effect!"
    else:
        assert p1_hand1 != p1_hand2
        
    print("PASS")

if __name__ == "__main__":
    try:
        test_determinism_same_seed()
        test_determinism_diff_seed()
        print("All tests passed!")
    except AssertionError as e:
        print(f"Test failed: {e}")
        exit(1)
    except Exception as e:
        import traceback
        traceback.print_exc()
        exit(1)
