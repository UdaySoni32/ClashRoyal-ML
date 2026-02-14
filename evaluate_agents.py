
import argparse
import numpy as np
import time
from clash_royale_env.envs.gym_env import ClashRoyaleEnv
from clash_royale_env.agents.random_agent import RandomAgent
from clash_royale_env.agents.scripted_agent import LaneSpamAgent

def run_match(env, agent1, agent2, render=False):
    # Reset Gym Env (Resets Core internally)
    obs, info = env.reset()
    terminated = False
    truncated = False
    total_reward = 0
    steps = 0
    
    core = env.env
    
    # We will loop until done, stepping CORE directly to allow P2 actions
    while not (terminated or truncated):
        # 1. P1 Action (Using Gym Obs)
        a1 = agent1.act(obs)
        
        # 2. P2 Action
        # Construct P2 Obs manually from Core State
        p2 = core.state.players[1]
        
        # Global: [Elixir, Time]
        # Core tick is absolute.
        # Gym obs uses normalized time.
        time_pct = core.state.tick / 3600.0 # Approx 3 mins in ticks (if 20fps)
        # Spec says 180s * 20 = 3600 ticks.
        
        # Hand Obs
        hand_obs = np.zeros((4, 3), dtype=np.float32)
        card_map = env.card_map
        for i, card in enumerate(p2.hand):
            cid = card_map.get(card.name.lower(), 0)
            ctype = 0 if card.type == 'unit' else 1
            hand_obs[i] = [cid, card.elixir_cost, ctype]
            
        p2_obs = {
            'global': np.array([p2.elixir, time_pct], dtype=np.float32),
            'hand': hand_obs
        }

        a2 = agent2.act(p2_obs) 
        
        # 3. Convert Actions to Core Format
        # A1 (CardIdx, X, Y)
        c1, x1, y1 = a1
        core_a1 = (int(c1), float(x1), float(y1)) if c1 < 4 else None
        
        # A2 (CardIdx, X, Y)
        c2, x2, y2 = a2
        core_a2 = (int(c2), float(x2), float(y2)) if c2 < 4 else None
        
        # 4. Step Core
        state, reward, terminated, info = core.step(action_p1=core_a1, action_p2=core_a2)
        
        # 5. Update Gym Obs for P1 (Next Step)
        obs = env._get_obs()
        
        steps += 1
        
        if steps % 100 == 0:
            towers_p1 = core.state.get_towers(0)
            hp_p1 = sum([t.hp for t in towers_p1])
            print(f"Match Steps: {steps}, P1 Towers: {len(towers_p1)}, P1 Total HP: {hp_p1}", end='\r')
        
        if render:
            pass # No rendering implemented yet in evaluate_agents
            
    # Return Winner (0=P1, 1=P2, -1=Draw)
    return core.winner if core.winner is not None else -1, steps

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--episodes', type=int, default=10)
    parser.add_argument('--render', action='store_true')
    args = parser.parse_args()
    
    env = ClashRoyaleEnv()
    
    agent1 = LaneSpamAgent(player_id=0, lane='left')
    agent2 = RandomAgent(player_id=1)
    
    print(f"Running {args.episodes} matches: LaneSpam (P1) vs Random (P2)")
    
    p1_wins = 0
    p2_wins = 0
    draws = 0
    
    for i in range(args.episodes):
        winner, steps = run_match(env, agent1, agent2, render=args.render)
        if winner == 0: p1_wins += 1
        elif winner == 1: p2_wins += 1
        else: draws += 1
        
        print(f"Match {i+1}: Winner={winner}, Steps={steps}")
        
    print("-" * 20)
    print(f"Results over {args.episodes} episodes:")
    print(f"P1 (LaneSpam) Wins: {p1_wins}")
    print(f"P2 (Random) Wins:   {p2_wins}")
    print(f"Draws:              {draws}")

if __name__ == "__main__":
    main()
