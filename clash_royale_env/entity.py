class Entity:
    def __init__(self, id: int, x: float, y: float, team: int):
        self.id = id
        self.x = x
        self.y = y
        self.team = team  # 0 for Player 1, 1 for Player 2
        self.hp = 0.0     # Default HP, should be overridden or set by subclasses

    def distance_to(self, other: 'Entity') -> float:
        return ((self.x - other.x)**2 + (self.y - other.y)**2)**0.5

    @property
    def is_alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, amount: float):
        self.hp -= amount

    def tick(self, dt: float, state):
        pass

    def __repr__(self):
        return f"Entity(id={self.id}, team={self.team}, pos=({self.x:.2f}, {self.y:.2f}))"
