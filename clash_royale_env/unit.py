from .entity import Entity

class Unit(Entity):
    def __init__(self, id: int, x: float, y: float, team: int, 
                 hp: float, damage: float, hit_speed: float, 
                 range_val: float, speed: float, target_type: str):
        super().__init__(id, x, y, team)
        self.hp = hp
        self.max_hp = hp
        self.damage = damage
        self.hit_speed = hit_speed        # seconds
        self.range = range_val
        self.speed = speed                # tiles per second
        self.target_type = target_type    # 'ground', 'building', 'any'
        
        # Internal state
        self.cooldown = 0.0
        self.current_target_id = None

    def tick(self, dt: float, state):
        if self.cooldown > 0:
            self.cooldown -= dt

        # 1. AI Logic: Determine State (Moving vs Attacking)
        # Check for valid target
        target = self._get_target(state)
        
        if target:
            dist = self.distance_to(target)
            if dist <= self.range:
                # In range: Attack!
                if self.cooldown <= 0:
                    target.take_damage(self.damage)
                    self.cooldown = self.hit_speed
                # Do NOT move while attacking
                return
            else:
                # Target exists but out of range: Move towards it
                pass
        else:
            # No target: Move towards nearest tower/bridge as default
            pass
            
        # If we got here, we are moving
        self.move(dt, state, target)

    def _get_target(self, state):
        # If we have a locked target, check if it's still valid
        if self.current_target_id is not None:
            target = state.get_entity(self.current_target_id)
            if target and target.is_alive:
                # Check range? Standard Clash logic: Once locked, stay locked until dead or out of range?
                # Actually, units usually re-target checks. 
                # For Phase 4: Simple "Find nearest valid" every tick is robust.
                # Optimization: In real engine, we don't scan all entities every tick.
                pass
            else:
                self.current_target_id = None
        
        # Scan for enemies
        enemy_team = 1 - self.team
        enemies = state.get_entities_by_team(enemy_team)
        
        # Filter by target_type
        valid_enemies = []
        for e in enemies:
            # Check if 'e' is a valid target for self
            # self.target_type: 'ground', 'building', 'any'
            # entity types: Unit (ground/air), Tower (building)
            
            is_building = hasattr(e, 'type') # Tower
            # We need a proper way to distinguish ground/air units.
            # Assuming Unit has `target_type` but seemingly not `transport_type`.
            # Let's assume for now:
            # - Tower is building
            # - Unit is... what? We need 'transport_type' on Unit.
            #   For now, let's infer: 'target_type'='air' -> likely flying? No, Musketeer targets 'any' but is ground.
            #   Let's add `is_flying` property to Unit or infer from name/stats.
            #   Better: Add `transport` to Unit in future.
            #   Phase 4 Simplification: 
            #   - If self.target_type == 'building' -> Only Towers (or building units)
            #   - If self.target_type == 'ground' -> Ground Units + Towers
            #   - If self.target_type == 'any' -> All
            
            is_targetable = True
            if self.target_type == 'building':
                if not is_building: is_targetable = False
            # For 'ground' and 'any', we need to know if target is air.
            # Let's assume ALL Units encountered so far are ground compatible unless stated (Minions=Air).
            # We need to fix Unit definition to include 'transport' type.
            
            if is_targetable:
                valid_enemies.append(e)
                
        if not valid_enemies:
            return None
            
        # Find nearest
        nearest = min(valid_enemies, key=lambda e: self.distance_to(e))
        
        # Logic adjustment: Most units have a "sight range" (aggro range).
        # If nearest is within sight, lock it.
        # If nothing in sight, go for towers (infinite sight for buildings?).
        # Phase 4 Simplification: Always find nearest enemy tower/unit globally.
        return nearest

    def move(self, dt: float, state, target=None):
        # Target is the Entity we want to attack.
        # If target is None, fallback to nearest enemy TOWER (default pathing).
        
        if target is None:
            enemy_team = 1 - self.team
            towers = state.get_towers(enemy_team)
            if not towers: return
            target = min(towers, key=lambda t: self.distance_to(t))

        # 2. Determine Next Waypoint (Bridge Logic) ...
        # (Reusing Phase 3 logic but adapting for dynamic target)
        
        target_x, target_y = target.x, target.y
        
        from .consts import RIVER_Y, BRIDGE_LEFT_X, BRIDGE_RIGHT_X
        
        should_use_bridge = False
        # Improved bridge logic: Only use bridge if 'flying' is False.
        # Needs 'transport' type. Assuming 'target_type'='air' implies flying (Minions) for this limited roster?
        # NO. Musketeer targets air but walks.
        # Let's check the constructor args we used in test_movement.
        # We didn't store 'transport'.
        # HACK for Phase 4: If target_type == 'building' (Giant) -> Ground.
        #                   If name == 'Minions' ... we don't have name.
        # Let's assume all units are ground except if we explicitly flag them.
        # We will fix this properly by adding `transport` field to Unit in Phase 5.
        # For now: assumes all are ground.
        
        is_flying = (self.target_type == 'air' and self.range < 2.0) # Hacky inference for Minion? No.
        # Let's just assume Ground for logic unless we know better.
        
        if (self.y < RIVER_Y and target.y > RIVER_Y) or \
           (self.y > RIVER_Y and target.y < RIVER_Y):
            should_use_bridge = True
        
        if should_use_bridge:
            d_left = abs(self.x - BRIDGE_LEFT_X)
            d_right = abs(self.x - BRIDGE_RIGHT_X)
            bridge_x = BRIDGE_LEFT_X if d_left < d_right else BRIDGE_RIGHT_X
            
            dist_to_river = abs(self.y - RIVER_Y)
            if dist_to_river > 0.5:
                target_x = bridge_x
                target_y = RIVER_Y

        # 3. Move
        dx = target_x - self.x
        dy = target_y - self.y
        dist = (dx**2 + dy**2)**0.5
        
        if dist < 0.1:
            return

        dx /= dist
        dy /= dist
        
        move_dist = self.speed * dt
        self.x += dx * move_dist
        self.y += dy * move_dist
        
        from .consts import GRID_WIDTH, GRID_HEIGHT
        self.x = max(0, min(GRID_WIDTH, self.x))
        self.y = max(0, min(GRID_HEIGHT, self.y))

    def __repr__(self):
        return f"Unit(id={self.id}, team={self.team}, hp={self.hp}, pos=({self.x:.2f}, {self.y:.2f}))"
