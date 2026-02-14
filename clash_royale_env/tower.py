from .entity import Entity

class Tower(Entity):
    def __init__(self, id: int, x: float, y: float, team: int, 
                 hp: float, damage: float, hit_speed: float, 
                 range_val: float, type_str: str):
        super().__init__(id, x, y, team)
        self.hp = hp
        self.max_hp = hp
        self.damage = damage
        self.hit_speed = hit_speed
        self.range = range_val
        self.type = type_str  # 'princess' or 'king'
        
        self.cooldown = 0.0

    def tick(self, dt: float, state):
        # Towers don't move, they only attack
        if self.cooldown > 0:
            self.cooldown -= dt
            
        # 1. Acquire Target if needed (or retarget every tick for simplicity/switching)
        # Towers target any enemy in range.
        enemy_team = 1 - self.team
        enemies = state.get_entities_by_team(enemy_team)
        
        # Filter by range
        in_range = [e for e in enemies if self.distance_to(e) <= self.range]
        
        if not in_range:
            return
            
        # Target closest
        target = min(in_range, key=lambda e: self.distance_to(e))
        
        # 2. Attack
        if self.cooldown <= 0:
            target.take_damage(self.damage)
            self.cooldown = self.hit_speed

    def __repr__(self):
        return f"Tower({self.type}, id={self.id}, team={self.team}, hp={self.hp})"
