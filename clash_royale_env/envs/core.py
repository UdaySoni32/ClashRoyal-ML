from ..state import GameState
from ..tower import Tower
from ..consts import TICK_RATE, MATCH_DURATION_TICKS, ELIXIR_REGEN_NORMAL_PER_TICK, DT

class ClashCoreEnv:
    def __init__(self):
        self.state = None
        self.winner = None

    def reset(self, seed=None, options=None):
        import random
        # Initialize RNG
        if seed is not None:
            self.np_random = random.Random(seed)
        else:
             # If no seed provided, use random one (or keep existing if we want gym semantics, but explicit is better)
             self.np_random = random.Random()
             
        self.state = GameState()
        self.winner = None
        
        # Reset Players with RNG
        for p in self.state.players:
            p.reset(self.np_random)
        
        # Spawn Towers
        # Stats from spec.md
        # Princess: HP 2534, Dmg 109, Speed 0.8, Range 7.5
        # King: HP 4008, Dmg 109, Speed 1.0, Range 7.0
        
        # Player 1 (Team 0, Bottom)
        # Left Princess (3, 7)
        self.state.add_entity(Tower(id=-1, x=3.0, y=7.0, team=0, hp=2534, damage=109, hit_speed=0.8, range_val=7.5, type_str='princess'))
        # Right Princess (14, 7)
        self.state.add_entity(Tower(id=-1, x=14.0, y=7.0, team=0, hp=2534, damage=109, hit_speed=0.8, range_val=7.5, type_str='princess'))
        # King (8.5, 3)
        self.state.add_entity(Tower(id=-1, x=8.5, y=3.0, team=0, hp=4008, damage=109, hit_speed=1.0, range_val=7.0, type_str='king'))
        
        # Player 2 (Team 1, Top)
        # Left Princess (3, 24)
        self.state.add_entity(Tower(id=-1, x=3.0, y=24.0, team=1, hp=2534, damage=109, hit_speed=0.8, range_val=7.5, type_str='princess'))
        # Right Princess (14, 24)
        self.state.add_entity(Tower(id=-1, x=14.0, y=24.0, team=1, hp=2534, damage=109, hit_speed=0.8, range_val=7.5, type_str='princess'))
        # King (8.5, 28)
        self.state.add_entity(Tower(id=-1, x=8.5, y=28.0, team=1, hp=4008, damage=109, hit_speed=1.0, range_val=7.0, type_str='king'))
        
        return self.state

    def step(self, action_p1=None, action_p2=None):
        """
        Actions: None (do nothing) or Tuple (card_index, x, y)
        """
        if self.state is None:
            raise RuntimeError("Call reset() before step()")

        self.state.tick += 1
        
        # 0. Process Actions
        # action_p1 = (card_idx, x, y) or None
        if action_p1 is not None:
            c_idx, x, y = action_p1
            self.state.players[0].play_card(c_idx, x, y, self.state)
            
        if action_p2 is not None:
            c_idx, x, y = action_p2
            self.state.players[1].play_card(c_idx, x, y, self.state)
        
        # 1. Elixir Regeneration
        # Normal (0-120s), Double (120s+)
        current_time_sec = self.state.tick / TICK_RATE
        regen_rate = ELIXIR_REGEN_NORMAL_PER_TICK
        
        # Double Elixir check (120s = 2 mins)
        if current_time_sec >= 120.0:
             # Actually, spec says "120s+". MATCH_DURATION is 180s.
             from ..consts import ELIXIR_REGEN_DOUBLE_PER_TICK
             regen_rate = ELIXIR_REGEN_DOUBLE_PER_TICK

        for p in self.state.players:
            p.elixir = min(10.0, p.elixir + regen_rate)

        # Update Entities (Movement + Combat)
        # Convert values to list to avoid runtime error if dictionary changes size
        keys = list(self.state.entities.keys())
        for eid in keys:
            entity = self.state.entities.get(eid)
            if entity:
                entity.tick(DT, self.state)

        # Cleanup Dead Entities & Check Win Condition (King Death)
        to_remove = []
        p0_king_alive = False
        p1_king_alive = False
        
        # Track tower counts/hp for tie-breaking
        p0_towers = 0
        p1_towers = 0
        # p0_lowest_tower_hp = 9999
        # p1_lowest_tower_hp = 9999
        
        for eid, entity in self.state.entities.items():
            if not entity.is_alive:
                to_remove.append(eid)
            else:
                if isinstance(entity, Tower):
                    if entity.team == 0:
                        p0_towers += 1
                        if entity.type == 'king': p0_king_alive = True
                    else:
                        p1_towers += 1
                        if entity.type == 'king': p1_king_alive = True
        
        for eid in to_remove:
            removed_entity = self.state.entities[eid]
            self.state.remove_entity(eid)
            # If a King died just now, handle it? 
            # Actually we check presence of Kings in the next block. 
            # But if both die same tick? (Draw potentially, or P1 bias?)
            # Logic below handles generic presence.
            
        # Win Conditions
        done = False
        winner = None # 0, 1, or -1 (Draw)

        # 1. King Death (Sudden Implementation: Instant Win)
        if not p0_king_alive and not p1_king_alive:
            done = True
            winner = -1 # Draw (Rare simu-kill)
        elif not p0_king_alive:
            done = True
            winner = 1
        elif not p1_king_alive:
            done = True
            winner = 0
            
        # 2. Time Limit
        # 3 min = 3600 ticks
        # 5 min = 6000 ticks (Max Overtime)
        
        if not done:
            if self.state.tick == 3600:
                # Regular Time End
                if p0_towers > p1_towers:
                    done = True
                    winner = 0
                elif p1_towers > p0_towers:
                    done = True
                    winner = 1
                else:
                    # Overtime!
                    pass 
            elif self.state.tick > 3600:
                # Sudden Death (Overtime)
                # Next tower kill wins?
                # Spec says "Next tower destruction ends game".
                # Logic: If towers count changed (someone lost a tower), match ends.
                # BUT wait, we don't have "previous_towers" state here easily.
                # Alternative: If towers unequal -> End.
                if p0_towers != p1_towers:
                    done = True
                    winner = 0 if p0_towers > p1_towers else 1
                
                # Max Overtime (5 min)
                if self.state.tick >= 6000:
                    done = True
                    # Tie-breaker (Lowest HP) - Not implemented fully yet, default to Draw
                    if p0_towers > p1_towers: winner = 0
                    elif p1_towers > p0_towers: winner = 1
                    else: winner = -1

        reward = 0.0
        if done:
            self.winner = winner
            if winner == 0: reward = 1.0
            elif winner == 1: reward = -1.0
            else: reward = 0.0

        info = {'winner': winner}

        return self.state, reward, done, info
