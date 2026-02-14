
from clash_royale_env.envs.core import ClashCoreEnv
from clash_royale_env.tower import Tower

def main():
    print("Initializing Clash Royale Game Over Demo")
    env = ClashCoreEnv()
    state = env.reset()
    
    print("Simulating King Tower Destruction...")
    
    # Get P2 King
    p2_king = [t for t in state.entities.values() if isinstance(t, Tower) and t.team == 1 and t.type == 'king'][0]
    
    # Damage it over 1 second
    for _ in range(20):
        # Apply massive damage
        p2_king.take_damage(200) # 200 * 20 = 4000. HP is 4008. Almost dead.
        state, reward, done, info = env.step()
        
        if done:
            print(f"Game Over at Tick {state.tick}! Winner: {info['winner']}")
            break
            
    # One more hit
    if not done:
        p2_king.take_damage(100)
        state, reward, done, info = env.step()
        print(f"Final Hit! Game Over? {done}. Winner: {info.get('winner')}")

if __name__ == "__main__":
    main()
