import json
import os
import random
from typing import Dict, List, Optional, Tuple
from datetime import datetime, date, timedelta
from game.board import GameBoard


class DailyChallenge:
    def __init__(self, width: int, height: int, mine_count: int, 
                 mine_positions: List[Tuple[int, int]], target_time: float):
        self.width = width
        self.height = height
        self.mine_count = mine_count
        self.mine_positions = mine_positions
        self.target_time = target_time
        self.date = date.today().isoformat()

    def to_dict(self) -> Dict:
        return {
            "width": self.width,
            "height": self.height,
            "mine_count": self.mine_count,
            "mine_positions": self.mine_positions,
            "target_time": self.target_time,
            "date": self.date
        }

    @staticmethod
    def from_dict(data: Dict) -> 'DailyChallenge':
        return DailyChallenge(
            data["width"],
            data["height"],
            data["mine_count"],
            data["mine_positions"],
            data["target_time"]
        )


class DailyChallengeManager:
    def __init__(self, save_dir: str = "daily_challenges"):
        self.save_dir = save_dir
        self._ensure_save_directory()
        self.current_challenge: Optional[DailyChallenge] = None
        self.player_records: Dict[str, Dict] = {}
        self._load_player_records()

    def _ensure_save_directory(self) -> None:
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)

    def _get_challenge_file_path(self, challenge_date: str) -> str:
        return os.path.join(self.save_dir, f"challenge_{challenge_date}.json")

    def _get_records_file_path(self) -> str:
        return os.path.join(self.save_dir, "player_records.json")

    def generate_daily_challenge(self) -> DailyChallenge:
        today = date.today().isoformat()
        
        existing_challenge = self._load_challenge(today)
        if existing_challenge:
            self.current_challenge = existing_challenge
            return existing_challenge
        
        random.seed(today)
        
        difficulty_configs = [
            (9, 9, 10, 60.0),
            (16, 16, 40, 180.0),
            (16, 30, 99, 300.0)
        ]
        
        config = random.choice(difficulty_configs)
        width, height, mine_count, target_time = config
        
        all_positions = [(x, y) for x in range(width) for y in range(height)]
        mine_positions = random.sample(all_positions, mine_count)
        
        challenge = DailyChallenge(width, height, mine_count, mine_positions, target_time)
        self._save_challenge(challenge)
        self.current_challenge = challenge
        
        random.seed()
        
        return challenge

    def _save_challenge(self, challenge: DailyChallenge) -> None:
        file_path = self._get_challenge_file_path(challenge.date)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(challenge.to_dict(), f, ensure_ascii=False, indent=2)

    def _load_challenge(self, challenge_date: str) -> Optional[DailyChallenge]:
        file_path = self._get_challenge_file_path(challenge_date)
        if not os.path.exists(file_path):
            return None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return DailyChallenge.from_dict(data)

    def get_current_challenge(self) -> Optional[DailyChallenge]:
        if not self.current_challenge:
            self.current_challenge = self.generate_daily_challenge()
        return self.current_challenge

    def create_board_from_challenge(self, challenge: DailyChallenge) -> GameBoard:
        board = GameBoard(challenge.width, challenge.height, challenge.mine_count, "classic")
        
        for x, y in challenge.mine_positions:
            if 0 <= x < board.width and 0 <= y < board.height:
                cell = board.get_cell(x, y)
                if cell:
                    cell.is_mine = True
        
        board._calculate_neighbor_mines()
        board.first_click = False
        
        return board

    def submit_record(self, time_elapsed: float, won: bool) -> bool:
        if not self.current_challenge:
            return False
        
        challenge_date = self.current_challenge.date
        
        if challenge_date not in self.player_records:
            self.player_records[challenge_date] = {
                "best_time": None,
                "attempts": 0,
                "wins": 0,
                "last_played": datetime.now().isoformat()
            }
        
        record = self.player_records[challenge_date]
        record["attempts"] += 1
        record["last_played"] = datetime.now().isoformat()
        
        if won:
            record["wins"] += 1
            if record["best_time"] is None or time_elapsed < record["best_time"]:
                record["best_time"] = time_elapsed
        
        self._save_player_records()
        return True

    def _load_player_records(self) -> None:
        file_path = self._get_records_file_path()
        if not os.path.exists(file_path):
            return
        
        with open(file_path, 'r', encoding='utf-8') as f:
            self.player_records = json.load(f)

    def _save_player_records(self) -> None:
        file_path = self._get_records_file_path()
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(self.player_records, f, ensure_ascii=False, indent=2)

    def get_challenge_record(self, challenge_date: str) -> Optional[Dict]:
        return self.player_records.get(challenge_date)

    def get_current_record(self) -> Optional[Dict]:
        if not self.current_challenge:
            return None
        return self.get_challenge_record(self.current_challenge.date)

    def get_leaderboard(self, days: int = 7) -> List[Dict]:
        leaderboard = []
        today = date.today()
        
        for i in range(days):
            challenge_date = (today - datetime.timedelta(days=i)).isoformat()
            record = self.get_challenge_record(challenge_date)
            
            if record:
                challenge = self._load_challenge(challenge_date)
                if challenge:
                    leaderboard.append({
                        "date": challenge_date,
                        "width": challenge.width,
                        "height": challenge.height,
                        "mine_count": challenge.mine_count,
                        "target_time": challenge.target_time,
                        "best_time": record.get("best_time"),
                        "attempts": record.get("attempts", 0),
                        "wins": record.get("wins", 0),
                        "completed": record.get("best_time") is not None
                    })
        
        return leaderboard

    def get_statistics(self) -> Dict:
        total_challenges = len(self.player_records)
        total_attempts = sum(record.get("attempts", 0) for record in self.player_records.values())
        total_wins = sum(record.get("wins", 0) for record in self.player_records.values())
        completed_challenges = sum(1 for record in self.player_records.values() 
                                  if record.get("best_time") is not None)
        
        best_times = [record.get("best_time") for record in self.player_records.values() 
                     if record.get("best_time") is not None]
        average_time = sum(best_times) / len(best_times) if best_times else 0
        
        return {
            "total_challenges": total_challenges,
            "total_attempts": total_attempts,
            "total_wins": total_wins,
            "completed_challenges": completed_challenges,
            "completion_rate": (completed_challenges / total_challenges * 100) if total_challenges > 0 else 0,
            "win_rate": (total_wins / total_attempts * 100) if total_attempts > 0 else 0,
            "average_time": average_time,
            "best_overall_time": min(best_times) if best_times else None
        }

    def is_challenge_completed(self) -> bool:
        if not self.current_challenge:
            return False
        record = self.get_current_record()
        return record is not None and record.get("best_time") is not None

    def get_challenge_progress(self) -> Dict:
        if not self.current_challenge:
            return {}
        
        record = self.get_current_record()
        if not record:
            return {
                "attempts": 0,
                "wins": 0,
                "best_time": None,
                "target_time": self.current_challenge.target_time,
                "completed": False
            }
        
        return {
            "attempts": record.get("attempts", 0),
            "wins": record.get("wins", 0),
            "best_time": record.get("best_time"),
            "target_time": self.current_challenge.target_time,
            "completed": record.get("best_time") is not None
        }

    def clear_all_records(self) -> bool:
        try:
            self.player_records.clear()
            self._save_player_records()
            return True
        except Exception as e:
            print(f"清除记录失败: {e}")
            return False
