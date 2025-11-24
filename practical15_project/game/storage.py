import json
from pathlib import Path
from typing import Optional
from .models import GameState

DATA_DIR = Path('data')
DATA_DIR.mkdir(exist_ok=True)
LAST_SAVE = DATA_DIR / 'last_save.json'
DEFAULT_SAVE = DATA_DIR / 'saved_game.json'

def save_game(state: GameState, path: Optional[Path]=None) -> bool:
    path = Path(path) if path else DEFAULT_SAVE
    try:
        path.write_text(json.dumps(state.to_dict(), ensure_ascii=False, indent=2), encoding='utf-8')
        # update last_save pointer
        LAST_SAVE.write_text(str(path), encoding='utf-8')
        return True
    except Exception as e:
        print(f'[storage] save error: {e}')
        return False

def load_game(path: Optional[Path]=None) -> Optional[GameState]:
    path = Path(path) if path else DEFAULT_SAVE
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
        return GameState.from_dict(data)
    except Exception as e:
        print(f'[storage] load error: {e}')
        return None

def last_save_path() -> Optional[Path]:
    if not LAST_SAVE.exists():
        return None
    try:
        p = Path(LAST_SAVE.read_text(encoding='utf-8').strip())
        return p if p.exists() else None
    except:
        return None
