from .models import Character, Stats, ParticipantState
from .engine import GameEngine
from .storage import save_game, load_game, last_save_path
from pathlib import Path
from tabulate import tabulate
import json

class GameCLI:
    def __init__(self):
        # load sample characters if exists
        self.characters = []
        sample = Path('data/sample_chars.json')
        if sample.exists():
            try:
                raw = json.loads(sample.read_text(encoding='utf-8'))
                for d in raw.get('characters', []):
                    self.characters.append(Character.from_dict(d))
            except Exception:
                pass
        self.engine = None

    def run(self):
        print('=== Text Game CLI (Persistence) ===')
        print('Type help for commands.')
        while True:
            raw = input('game> ').strip()
            if not raw:
                continue
            parts = raw.split()
            cmd = parts[0].lower()
            args = parts[1:]
            try:
                if cmd == 'help':
                    self.help()
                elif cmd == 'list':
                    self.cmd_list()
                elif cmd == 'show':
                    self.cmd_show(args)
                elif cmd == 'add':
                    self.cmd_add()
                elif cmd == 'battle':
                    self.cmd_battle()
                elif cmd == 'step':
                    self.cmd_step()
                elif cmd == 'history':
                    self.cmd_history()
                elif cmd == 'save':
                    fname = args[0] if args else None
                    self.cmd_save(fname)
                elif cmd == 'load':
                    fname = args[0] if args else None
                    self.cmd_load(fname)
                elif cmd == 'resume':
                    self.cmd_resume()
                elif cmd in ('exit','quit'):
                    print('Bye.')
                    break
                else:
                    print('Unknown command. help for list.')
            except Exception as e:
                print(f'[Error] {e}')

    def help(self):
        print('Commands:')
        print('  list                 - list characters')
        print('  show <id|name>       - show details')
        print('  add                  - add character')
        print('  battle               - start battle')
        print('  step                 - perform one round')
        print('  history              - show history')
        print('  save [filename]      - save current game')
        print('  load [filename]      - load game')
        print('  resume               - load last save')
        print('  exit                 - quit')

    def cmd_list(self):
        if not self.characters:
            print('No characters.')
            return
        table = [[c.id, c.name, c.class_name, c.level, c.stats.health] for c in self.characters]
        print(tabulate(table, headers=['id','name','class','lvl','hp']))

    def cmd_show(self, args):
        if not args:
            print('Usage: show <id|name>')
            return
        key = args[0]
        found = next((c for c in self.characters if str(c.id)==key or c.name.lower()==key.lower()), None)
        if not found:
            print('Not found.')
            return
        print(json.dumps(found.to_dict(), ensure_ascii=False, indent=2))

    def cmd_add(self):
        name = input('Name: ').strip() or 'New'
        race = input('Race: ').strip() or 'Human'
        cls = input('Class: ').strip() or 'Adventurer'
        try:
            level = int(input('Level: ').strip() or '1')
        except:
            level = 1
        try:
            hp = int(input('HP: ').strip() or '100')
        except:
            hp = 100
        try:
            atk = int(input('ATK: ').strip() or '10')
        except:
            atk = 10
        try:
            armor = int(input('Armor: ').strip() or '0')
        except:
            armor = 0
        try:
            resist = float(input('Resist (0..1): ').strip() or '0.0')
        except:
            resist = 0.0
        try:
            speed = int(input('Speed: ').strip() or '100')
        except:
            speed = 100
        nid = str(len(self.characters)+1)
        stats = Stats(health=hp, damage=atk, armor=armor, resist=resist, speed=speed)
        ch = Character(id=nid, name=name, race=race, class_name=cls, level=level, stats=stats)
        self.characters.append(ch)
        print(f'Added {ch.name} (id={ch.id})')

    def cmd_battle(self):
        if len(self.characters) < 2:
            print('Need >=2 characters.')
            return
        ids = input('Enter ids (comma) e.g. 1,2: ').strip()
        if not ids:
            return
        chosen=[]
        for tok in ids.split(','):
            key=tok.strip()
            found = next((c for c in self.characters if str(c.id)==key or c.name.lower()==key.lower()), None)
            if found:
                chosen.append(found)
        if len(chosen)<2:
            print('Need at least 2 valid participants.')
            return
        parts=[ParticipantState(char=c, current_hp=c.stats.health) for c in chosen]
        self.engine = GameEngine(parts)
        print('Battle started with:', ', '.join([p.char.name for p in parts]))

    def cmd_step(self):
        if not self.engine:
            print('No active battle.')
            return
        state = self.engine.step_round()
        print(f'Round {state.tick} done.')
        for p in state.participants:
            print(f'{p.char.name}: HP={p.current_hp}')
        if self.engine.is_over():
            w = self.engine.get_winner()
            print(f'Battle over. Winner: {w.char.name}' if w else 'Battle over. No winner.')
            save_game(state)
            self.engine = None

    def cmd_history(self):
        if not self.engine:
            print('No active battle.')
            return
        for rec in self.engine.state.history:
            print(f'[{rec.tick}] {rec.actor_id}->{rec.target_id}: {rec.action} dmg={rec.damage} hp_after={rec.defender_hp_after}')

    def cmd_save(self, fname=None):
        if not self.engine:
            print('No active game to save.')
            return
        path = Path(fname) if fname else None
        ok = save_game(self.engine.state, path)
        print('Saved.' if ok else 'Save failed.')

    def cmd_load(self, fname=None):
        path = Path(fname) if fname else None
        state = load_game(path)
        if not state:
            print('Load failed or file not found.')
            return
        parts = [ParticipantState.from_dict(p.to_dict()) for p in state.participants]
        self.engine = GameEngine(parts)
        self.engine.state.tick = state.tick
        self.engine.state.history = state.history
        print('Loaded game.')

    def cmd_resume(self):
        p = last_save_path()
        if not p:
            print('No last save found.')
            return
        state = load_game(p)
        if not state:
            print('Failed to load last save.')
            return
        parts = [ParticipantState.from_dict(p.to_dict()) for p in state.participants]
        self.engine = GameEngine(parts)
        self.engine.state.tick = state.tick
        self.engine.state.history = state.history
        print(f'Resumed from {p}')
