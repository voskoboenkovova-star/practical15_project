from game.storage import save_game, load_game
from game.models import GameState, ParticipantState, TurnRecord, Character, Stats
from pathlib import Path

def test_save_load_roundtrip(tmp_path):
    stats = Stats(health=10, damage=2, armor=0, resist=0.0, speed=10)
    char = Character(id='t1', name='T', race='Human', class_name='F', level=1, stats=stats)
    part = ParticipantState(char=char, current_hp=10)
    state = GameState(participants=[part], tick=1, history=[TurnRecord(tick=1, actor_id='t1', target_id='', action='pass', damage=0, defender_hp_after=10)])
    path = tmp_path / 'save.json'
    assert save_game(state, path)
    loaded = load_game(path)
    assert loaded is not None
    assert loaded.tick == 1
    assert len(loaded.participants) == 1
