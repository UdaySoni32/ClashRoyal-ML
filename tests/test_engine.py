
from clash_royale_env.envs.core import ClashCoreEnv

def test_engine_initialization():
    env = ClashCoreEnv()
    state = env.reset()
    assert state.tick == 0
    assert len(state.players) == 2
    assert state.players[0].elixir == 5.0

def test_engine_loop_basics():
    env = ClashCoreEnv()
    env.reset()
    
    # Run 100 ticks
    for _ in range(100):
        state, reward, done, info = env.step()
        assert not done
        
    assert state.tick == 100
    # Elixir should have regenerated
    # 100 ticks = 5 seconds
    # Elixir regen = 0.357 * 5 = 1.785
    # Total ~ 6.785
    expected_elixir = 5.0 + (0.357 * 5)
    # Allow small float error
    assert abs(state.players[0].elixir - expected_elixir) < 0.1

def test_full_match_completion():
    env = ClashCoreEnv()
    env.reset()
    
    done = False
    while not done:
        _, _, done, _ = env.step()
        

if __name__ == "__main__":
    try:
        test_engine_initialization()
        print("test_engine_initialization: PASS")
        test_engine_loop_basics()
        print("test_engine_loop_basics: PASS")
        test_full_match_completion()
        print("test_full_match_completion: PASS")
        print("All tests passed!")
    except AssertionError as e:
        print(f"Test failed: {e}")
        exit(1)
    except Exception as e:
        print(f"An error occurred: {e}")
        exit(1)

