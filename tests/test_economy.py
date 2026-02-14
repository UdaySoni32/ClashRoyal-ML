
from clash_royale_env.envs.core import ClashCoreEnv
from clash_royale_env.consts import TICK_RATE, ELIXIR_REGEN_NORMAL, ELIXIR_REGEN_DOUBLE

def test_elixir_regen():
    env = ClashCoreEnv()
    state = env.reset()
    
    # Initial Elixir = 5.0
    p1 = state.players[0]
    assert p1.elixir == 5.0
    
    # Run 1 second (20 ticks)
    for _ in range(20):
        env.step()
        
    # Should gain ELIXIR_REGEN_NORMAL amount
    expected = 5.0 + ELIXIR_REGEN_NORMAL
    assert abs(p1.elixir - expected) < 0.01
    
    # Verify Cap at 10.0
    # Run for 100 seconds
    for _ in range(2000):
        env.step()
        
    assert p1.elixir == 10.0
    print("test_elixir_regen: PASS")

def test_card_cycle():
    env = ClashCoreEnv()
    state = env.reset()
    p1 = state.players[0]
    p1.elixir = 10.0 # Full elixir
    
    initial_hand = [c.name for c in p1.hand]
    first_card = p1.hand[0]
    first_queue = p1.queue[0]
    
    # Play first card (Index 0) at (5,5)
    # Action format: (card_index, x, y)
    action_p1 = (0, 5.0, 5.0)
    
    env.step(action_p1=action_p1)
    
    # 1. Check Elixir Cost handling
    expected_elixir = 10.0 - first_card.elixir_cost + (ELIXIR_REGEN_NORMAL / TICK_RATE)
    assert abs(p1.elixir - expected_elixir) < 0.1
    
    # 2. Check Entity Spawn
    # Should be 1 unit (plus any initial setup?)
    # Newest entity should be the one we spawned.
    # We don't easily know the ID, but we can check count or last added.
    # In empty env, entities=0 initially? (No, core.reset() is empty currently)
    # Wait, in Phase 5 verify plan I didn't change reset() to spawn towers yet.
    # So entities should be 1.
    assert len(state.entities) >= 1
    
    # 3. Check Card Cycle
    # Old card 0 should be gone.
    # New card 0 should be old card 1?
    # No, usually: remove index, append new.
    # If pop(0), then index 1 becomes 0.
    # Implementation: self.hand.pop(card_index) -> All shift left.
    # self.hand.append(next_card)
    
    new_hand = [c.name for c in p1.hand]
    
    assert len(new_hand) == 4
    assert new_hand[0] == initial_hand[1] # Shifted
    assert new_hand[3] == first_queue.name # New card at end
    
    # Check Queue rotation
    # Old first_queue is gone from queue (now in hand)
    # Played card is at back of queue
    assert p1.queue[-1].name == first_card.name
    
    print("test_card_cycle: PASS")

def test_invalid_actions():
    env = ClashCoreEnv()
    state = env.reset()
    p1 = state.players[0]
    p1.elixir = 0.0 # No elixir
    
    # Try to play card
    action_p1 = (0, 5.0, 5.0)
    env.step(action_p1=action_p1)
    
    # Should fail silently (no spawn, no elixir change, no cycle)
    assert len(state.entities) == 0
    assert len(p1.hand) == 4
    
    # Try out of bounds
    p1.elixir = 10.0
    action_p1 = (0, -5.0, 5.0) # Invalid X
    env.step(action_p1=action_p1)
    
    assert len(state.entities) == 0
    
    print("test_invalid_actions: PASS")

if __name__ == "__main__":
    try:
        test_elixir_regen()
        test_card_cycle()
        test_invalid_actions()
        print("All tests passed!")
    except AssertionError as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
    except Exception as e:
        import traceback
        traceback.print_exc()
        exit(1)
