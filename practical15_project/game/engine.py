from typing import List, Optional
from .models import ParticipantState, TurnRecord, GameState, Character, Stats
import random

def compute_damage(attacker: Stats, defender: Stats, attack_type: str = 'physical',
                   penetration_flat: int=0, penetration_percent: float=0.0) -> int:
    base = attacker.damage
    if attack_type == 'physical':
        armor_effective = max(0, defender.armor - penetration_flat)
        after_armor = base - armor_effective
        if after_armor <= 0:
            return 0
        resist_effective = max(0.0, defender.resist - penetration_percent)
        damage = int(after_armor * (1.0 - resist_effective))
        return max(0, damage)
    else:
        resist_effective = max(0.0, defender.resist - penetration_percent)
        damage = int(base * (1.0 - resist_effective))
        return max(0, damage)

class GameEngine:
    def __init__(self, participants: List[ParticipantState]):
        self.state = GameState(participants=participants, tick=0, history=[])

    def is_over(self) -> bool:
        alive = [p for p in self.state.participants if p.current_hp > 0]
        return len(alive) <= 1

    def get_winner(self) -> Optional[ParticipantState]:
        alive = [p for p in self.state.participants if p.current_hp > 0]
        return alive[0] if len(alive)==1 else None

    def step_round(self) -> GameState:
        self.state.tick += 1
        order = sorted(self.state.participants, key=lambda p: p.char.stats.speed, reverse=True)
        for actor in order:
            if actor.current_hp <= 0:
                continue
            targets = [p for p in self.state.participants if p is not actor and p.current_hp>0]
            if not targets:
                break
            target = random.choice(targets)
            dmg = compute_damage(actor.char.stats, target.char.stats)
            target.current_hp = max(0, target.current_hp - dmg)
            rec = TurnRecord(tick=self.state.tick, actor_id=actor.char.id,
                             target_id=target.char.id, action='attack',
                             damage=dmg, defender_hp_after=target.current_hp)
            self.state.history.append(rec)
        return self.state

    def perform_action(self, actor_id: str, action: str, target_id: Optional[str]=None, **kwargs) -> Optional[TurnRecord]:
        actor = next((p for p in self.state.participants if p.char.id==actor_id and p.current_hp>0), None)
        if not actor:
            return None
        if action=='attack':
            target = next((p for p in self.state.participants if p.char.id==target_id and p.current_hp>0), None)
            if not target:
                return None
            penetration_flat = int(kwargs.get('penetration_flat',0))
            penetration_percent = float(kwargs.get('penetration_percent',0.0))
            dmg = compute_damage(actor.char.stats, target.char.stats, attack_type=kwargs.get('attack_type','physical'),
                                 penetration_flat=penetration_flat, penetration_percent=penetration_percent)
            target.current_hp = max(0, target.current_hp - dmg)
            rec = TurnRecord(tick=self.state.tick, actor_id=actor.char.id, target_id=target.char.id,
                             action='attack', damage=dmg, defender_hp_after=target.current_hp, note=kwargs.get('note',''))
            self.state.history.append(rec)
            return rec
        elif action=='pass':
            rec = TurnRecord(tick=self.state.tick, actor_id=actor.char.id, target_id='', action='pass',
                             damage=0, defender_hp_after=actor.current_hp)
            self.state.history.append(rec)
            return rec
        else:
            rec = TurnRecord(tick=self.state.tick, actor_id=actor.char.id, target_id=(target_id or ''),
                             action=action, damage=0, defender_hp_after=actor.current_hp, note='not_impl')
            self.state.history.append(rec)
            return rec
