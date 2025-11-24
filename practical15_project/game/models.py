from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any, Optional

@dataclass
class Stats:
    health: int
    damage: int
    armor: int
    resist: float
    speed: int

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> 'Stats':
        return Stats(
            health=int(d.get('health', d.get('hp', 100))),
            damage=int(d.get('damage', d.get('atk', 10))),
            armor=int(d.get('armor', d.get('def', 0))),
            resist=float(d.get('resist', 0.0)),
            speed=int(d.get('speed', 100))
        )

@dataclass
class Character:
    id: str
    name: str
    race: str
    class_name: str
    level: int
    stats: Stats
    image_url: str = ""
    notes: str = ""
    inventory: List[str] = field(default_factory=list)

    def to_dict(self):
        d = asdict(self)
        d['class'] = d.pop('class_name')
        d['stats'] = self.stats.to_dict()
        return d

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> 'Character':
        stats = Stats.from_dict(d.get('stats', {}))
        return Character(
            id=str(d.get('id', d.get('name',''))),
            name=d.get('name',''),
            race=d.get('race',''),
            class_name=d.get('class', d.get('class_name','')),
            level=int(d.get('level',1)),
            stats=stats,
            image_url=d.get('image_url', d.get('image','')),
            notes=d.get('notes',''),
            inventory=d.get('inventory', []) or []
        )

@dataclass
class ParticipantState:
    char: Character
    current_hp: int

    def to_dict(self):
        return {'char': self.char.to_dict(), 'current_hp': self.current_hp}

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> 'ParticipantState':
        return ParticipantState(char=Character.from_dict(d['char']), current_hp=int(d['current_hp']))

@dataclass
class TurnRecord:
    tick: int
    actor_id: str
    target_id: str
    action: str
    damage: int
    defender_hp_after: int
    note: str = ""

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> 'TurnRecord':
        return TurnRecord(**d)

@dataclass
class GameState:
    participants: List[ParticipantState]
    tick: int = 0
    history: List[TurnRecord] = field(default_factory=list)

    def to_dict(self):
        return {
            'participants': [p.to_dict() for p in self.participants],
            'tick': self.tick,
            'history': [h.to_dict() for h in self.history]
        }

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> 'GameState':
        parts = [ParticipantState.from_dict(p) for p in d.get('participants', [])]
        hist = [TurnRecord.from_dict(h) for h in d.get('history', [])]
        return GameState(participants=parts, tick=int(d.get('tick',0)), history=hist)
