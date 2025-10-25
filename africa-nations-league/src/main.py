"""
Africa Nations League - single file version (student-style)

I merged everything here so it can run from one file. It's not as fancy as a
real package, but it works and it's easier to read in one place.
"""

from __future__ import annotations

import json
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple


# ==========================
# Models
# ==========================


class Team:
    def __init__(self, name: str, goalkeeping: int, defending: int, midfield: int, attack: int):
        self.name = name
        self.goalkeeping = int(goalkeeping)
        self.defending = int(defending)
        self.midfield = int(midfield)
        self.attack = int(attack)

    @staticmethod
    def from_dict(d: dict) -> "Team":
        # try to support different key names just in case
        return Team(
            name=d.get("name") or d.get("team") or "Unknown",
            goalkeeping=d.get("GK") or d.get("goalkeeping") or d.get("goalkeeping_rating") or 50,
            defending=d.get("DEF") or d.get("defending") or d.get("defending_rating") or 50,
            midfield=d.get("MID") or d.get("midfield") or d.get("midfield_rating") or 50,
            attack=d.get("ATT") or d.get("attack") or d.get("striker_rating") or d.get("strikers") or 50,
        )

    def overall_rating(self) -> float:
        return (self.goalkeeping + self.defending + self.midfield + self.attack) / 4

    def __repr__(self) -> str:
        return f"Team(name={self.name!r}, GK={self.goalkeeping}, DEF={self.defending}, MID={self.midfield}, ATT={self.attack})"


RoundName = str  # "QF", "SF", "F"


@dataclass
class MatchPair:
    a: Team
    b: Team
    winner: Optional[Team] = None


class Tournament:
    def __init__(self, teams: List[Team]):
        if len(teams) != 8:
            raise ValueError("Tournament must start with 8 teams")
        self.teams = teams[:]  # keep original order from draw
        self.rounds: dict[RoundName, List[MatchPair]] = {"QF": [], "SF": [], "F": []}
        self.current_round: RoundName = "QF"
        self.winner: Optional[Team] = None
        self.runner_up: Optional[Team] = None
        self.create_schedule()

    def create_schedule(self) -> List[Tuple[Team, Team]]:
        # Pair in order for quarter-finals: (0,1), (2,3), (4,5), (6,7)
        self.rounds["QF"] = [MatchPair(self.teams[i], self.teams[i + 1]) for i in range(0, 8, 2)]
        return [(m.a, m.b) for m in self.rounds["QF"]]

    def get_round_pairs(self, rnd: RoundName) -> List[Tuple[Team, Team, Optional[Team]]]:
        return [(m.a, m.b, m.winner) for m in self.rounds[rnd]]

    def set_match_winner(self, rnd: RoundName, index: int, winner: Team) -> None:
        m = self.rounds[rnd][index]
        if winner.name not in (m.a.name, m.b.name):
            raise ValueError("Winner must be one of the match teams")
        m.winner = winner

    def advance_round_if_ready(self) -> None:
        cur = self.current_round
        if any(mp.winner is None for mp in self.rounds[cur]):
            return
        winners = [mp.winner for mp in self.rounds[cur]]  # type: ignore
        if cur == "QF":
            self.rounds["SF"] = [MatchPair(winners[0], winners[1]), MatchPair(winners[2], winners[3])]
            self.current_round = "SF"
        elif cur == "SF":
            self.rounds["F"] = [MatchPair(winners[0], winners[1])]
            self.current_round = "F"
        elif cur == "F":
            self.winner = winners[0]
            # runner-up is just the other finalist
            f = self.rounds["F"][0]
            self.runner_up = f.a if f.b == self.winner else f.b

    def is_complete(self) -> bool:
        return self.winner is not None

    def bracket_lines(self) -> List[str]:
        # Render a simple ASCII bracket (not perfect but readable)
        names = [t.name for t in self.teams]
        qf = self.rounds["QF"]
        sf = self.rounds["SF"]
        f = self.rounds["F"]

        def wlabel(mp: Optional[MatchPair], default: str) -> str:
            if mp is None:
                return default
            return mp.winner.name if mp.winner else default

        sf1 = sf[0] if len(sf) > 0 else None
        sf2 = sf[1] if len(sf) > 1 else None
        fin = f[0] if len(f) > 0 else None

        lines = [
            f"{names[0]:<16} -----",
            f"            |--- {wlabel(qf[0], 'Winner Match 1'): <18} ---",
            f"{names[1]:<16} -----                     |",
            f"                                  |--- {wlabel(sf1, 'Winner Semi Final 1'): <18} ---",
            f"{names[2]:<16} -----                     |",
            f"            |--- {wlabel(qf[1], 'Winner Match 2'): <18} ---",
            f"{names[3]:<16} -----",
            f"                                                    |--- {wlabel(fin, 'WINNER')}",
            f"{names[4]:<16} -----",
            f"            |--- {wlabel(qf[2], 'Winner Match 3'): <18} ---",
            f"{names[5]:<16} -----                     |",
            f"                                  |--- {wlabel(sf2, 'Winner Semi Final 2'): <18} ---",
            f"{names[6]:<16} -----                     |",
            f"            |--- {wlabel(qf[3], 'Winner Match 4'): <18} ---",
            f"{names[7]:<16} -----",
            f"==============================================",
        ]
        return lines


# ==========================
# Services and utils (all in one place)
# ==========================


def _script_root() -> Path:
    # directory where this script lives
    return Path(__file__).resolve().parent


def _storage_candidates(filename: str) -> List[Path]:
    # Try a few likely paths (because sometimes the project is run from different places)
    # Put local paths first so we don't recreate old package folders.
    p = _script_root()
    return [
        p / filename,  # next to this script
        p / "storage" / filename,  # src/storage
        p.parent / "storage" / filename,  # one level up storage
        # legacy locations (won't be created if not present)
        p / "anl" / "storage" / filename,
        p.parent / "anl" / "storage" / filename,
    ]


def load_nations() -> List[Team]:
    # Read teams from JSON if available
    for path in _storage_candidates("nations.json"):
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                return [Team.from_dict(x) for x in data]
            except Exception:
                # if file is broken, we just keep going to fallback
                pass
    # Fallback minimal list (not accurate, but enough to run)
    fallback = [
        {"name": "Senegal", "GK": 75, "DEF": 78, "MID": 80, "ATT": 82},
        {"name": "DR Congo", "GK": 70, "DEF": 74, "MID": 76, "ATT": 79},
        {"name": "Libya", "GK": 68, "DEF": 70, "MID": 72, "ATT": 74},
        {"name": "Tanzania", "GK": 67, "DEF": 69, "MID": 71, "ATT": 73},
        {"name": "Cabo Verde", "GK": 72, "DEF": 74, "MID": 75, "ATT": 77},
        {"name": "Madagascar", "GK": 65, "DEF": 66, "MID": 68, "ATT": 70},
        {"name": "Burkina Faso", "GK": 71, "DEF": 73, "MID": 74, "ATT": 76},
        {"name": "Mali", "GK": 72, "DEF": 74, "MID": 76, "ATT": 78},
        {"name": "Cameroon", "GK": 74, "DEF": 76, "MID": 78, "ATT": 80},
        {"name": "Ghana", "GK": 73, "DEF": 74, "MID": 75, "ATT": 77},
    ]
    return [Team.from_dict(x) for x in fallback]


def draw_eight(teams: List[Team]) -> List[Team]:
    if len(teams) < 8:
        raise ValueError("Need at least 8 teams to draw")
    pool = teams[:]
    drawn: List[Team] = []
    while len(drawn) < 8:
        i = random.randrange(len(pool))
        drawn.append(pool.pop(i))
    return drawn


def _win_probability(a: Team, b: Team) -> float:
    # A tiny formula that considers both attacks vs opponent defense+mid+gk
    denom_a = a.attack + b.defending + b.midfield + b.goalkeeping
    denom_b = b.attack + a.defending + a.midfield + a.goalkeeping
    score_a = (a.attack / denom_a) if denom_a > 0 else 0.5
    score_b = (b.attack / denom_b) if denom_b > 0 else 0.5
    p_a = (score_a / (score_a + score_b)) if (score_a + score_b) > 0 else 0.5
    return max(0.0, min(1.0, p_a))


def simulate_match(a: Team, b: Team) -> Tuple[Team, float, float, float]:
    p_a = _win_probability(a, b)
    p_b = 1 - p_a
    roll = random.random()
    winner = a if roll < p_a else b
    return winner, p_a, p_b, roll


def simulate_round(t: Tournament) -> List[str]:
    lines: List[str] = []
    rnd = t.current_round
    for mp in t.rounds[rnd]:
        if mp.winner is not None:
            continue
        w, p_a, p_b, roll = simulate_match(mp.a, mp.b)
        mp.winner = w
        lines.append(f"{mp.a.name} vs {mp.b.name}")
        lines.append(f"  {mp.a.name} win probability: {p_a:.2f}")
        lines.append(f"  {mp.b.name} win probability: {p_b:.2f}")
        lines.append(f"  Random roll: {roll:.2f}")
        lines.append(f"  Winner: {w.name}\n")
    t.advance_round_if_ready()
    return lines


def simulate_to_end(t: Tournament, delay: float = 0.0) -> List[str]:
    lines: List[str] = []
    while not t.is_complete():
        if delay:
            time.sleep(delay)
        lines.extend(simulate_round(t))
    return lines


def _sleep(ms: int = 600):
    try:
        time.sleep(ms / 1000.0)
    except Exception:
        pass


# ==========================
# History storage helper
# ==========================


def _next_year(start_year: int, existing: List[dict]) -> int:
    years = [x.get("year", start_year) for x in existing]
    return (max(years) + 4) if years else start_year


class HistoryService:
    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.data = self.load_history()

    def load_history(self) -> dict:
        try:
            raw = json.loads(self.storage_path.read_text(encoding="utf-8"))
            return raw if isinstance(raw, dict) else {"history": raw}
        except FileNotFoundError:
            return {"history": []}
        except Exception:
            return {"history": []}

    def save_history(self) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")

    def add_winner(self, winner: str, second: str, start_year: int = 2025) -> int:
        year = _next_year(start_year, self.data.get("history", []))
        self.data.setdefault("history", []).append({"year": year, "winner": winner, "second": second})
        self.save_history()
        return year

    def get_history(self) -> List[dict]:
        return self.data.get("history", [])


# ==========================
# CLI (simple menu)
# ==========================


class Menu:
    def __init__(self):
        self.options = {
            "1": "Create tournament",
            "2": "Simulate round",
            "3": "Simulate tournament",
            "4": "View tournament history",
            "5": "Exit",
        }
        self.tournament: Optional[Tournament] = None
        self.teams_pool = load_nations()
        # Try to use an existing history file if found, else default to local history.json
        candidates = _storage_candidates("history.json")
        chosen = None
        for c in candidates:
            if c.exists():
                chosen = c
                break
        if chosen is None:
            chosen = _script_root() / "history.json"
        self.history = HistoryService(chosen)

    def display(self):
        # I kept it simple: choose once per loop
        while True:
            self._print_header()
            self._print_menu()
            choice = input("\nEnter choice number: ").strip()
            if choice == "1":
                self.create_tournament()
            elif choice == "2":
                self.simulate_round_cli()
            elif choice == "3":
                self.simulate_tournament_cli()
            elif choice == "4":
                self._view_history()
            elif choice == "5":
                print("Exiting program. Goodbye!")
                break
            else:
                print("Invalid option. Please try again.")
            _sleep(500)

    def _print_header(self):
        print("Welcome to Africa Nations League!\n")
        print("=== Africa Nations League ===")

    def _print_menu(self):
        print("Select an option (the program runs once and then exits):")
        for k in sorted(self.options.keys(), key=int):
            print(f" {k}. {self.options[k]}")

    def create_tournament(self):
        if self.tournament and not self.tournament.is_complete():
            print("Can not start a new tournament when there is one in progress...")
            return
        draw = draw_eight(self.teams_pool)
        self.tournament = Tournament(draw)
        print("\n=== Tournament Bracket: Road to the Winner ===\n")
        print("\n".join(self.tournament.bracket_lines()))

    def simulate_round_cli(self):
        if not self.tournament:
            print("Start a tournament to simulate rounds...")
            return
        if self.tournament.is_complete():
            print(f"Champion for this edition is: {self.tournament.winner.name}")
            return
        lines = simulate_round(self.tournament)
        print("\n".join(lines))
        print("\n=== Tournament Bracket: Road to the Winner ===\n")
        print("\n".join(self.tournament.bracket_lines()))
        if self.tournament.is_complete():
            champ = self.tournament.winner.name
            runner = self.tournament.runner_up.name
            print(f"\nChampion for this edition is: {champ}")
            self.history.add_winner(champ, runner)

    def simulate_tournament_cli(self):
        if not self.tournament:
            print("Start a tournament to simulate it...")
            return
        if self.tournament.is_complete():
            print(f"Champion for this edition is: {self.tournament.winner.name}")
            return
        print("Simulating tournament...\n")
        lines = simulate_to_end(self.tournament, delay=0.0)
        print("\n".join(lines))
        print("\n=== Tournament Bracket: Road to the Winner ===\n")
        print("\n".join(self.tournament.bracket_lines()))
        champ = self.tournament.winner.name
        runner = self.tournament.runner_up.name
        print(f"\nChampion for this edition is: {champ}")
        self.history.add_winner(champ, runner)

    def _view_history(self):
        rows = self.history.get_history()
        print("\n=== Tournament History ===")
        print("Year     Winner          2nd Place")
        print("-------------------------------")
        for row in rows:
            print(f"{row.get('year')}:     {row.get('winner'): <15} - {row.get('second'): >12}")
        if not rows:
            print("")


def main():
    menu = Menu()
    menu.display()


if __name__ == "__main__":
    main()