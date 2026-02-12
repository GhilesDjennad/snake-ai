import sqlite3
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import os

DB_PATH = "database/saves.db"


def get_conn():
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn



def init_db():
    with get_conn() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            started_at TEXT NOT NULL,
            finished_at TEXT,
            grid_type TEXT NOT NULL,     -- SIMPLE / OBSTACLES
            algo TEXT NOT NULL,          -- MANUAL / A* / RL
            score INTEGER NOT NULL DEFAULT 0,
            steps INTEGER NOT NULL DEFAULT 0,
            duration_ms INTEGER NOT NULL DEFAULT 0
        );
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_games_started_at ON games(started_at);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_games_algo ON games(algo);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_games_grid_algo ON games(grid_type, algo);")


@dataclass
class GameSession:
    started_at: datetime
    grid_type: str
    algo: str
    game_id: Optional[int] = None
    steps: int = 0
    score: int = 0


def start_game(grid_type: str, algo: str) -> GameSession:
    init_db()
    started = datetime.now()

    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO games(started_at, grid_type, algo, score, steps, duration_ms) VALUES(?,?,?,?,?,?)",
            (started.isoformat(timespec="seconds"), grid_type, algo, 0, 0, 0)
        )
        game_id = cur.lastrowid

    return GameSession(started_at=started, grid_type=grid_type, algo=algo, game_id=game_id)


def end_game(session: GameSession, final_score: int, steps: int):
    finished = datetime.now()
    duration_ms = int((finished - session.started_at).total_seconds() * 1000)

    with get_conn() as conn:
        conn.execute("""
            UPDATE games
            SET finished_at = ?, score = ?, steps = ?, duration_ms = ?
            WHERE id = ?
        """, (finished.isoformat(timespec="seconds"), int(final_score), int(steps), duration_ms, session.game_id))


# --- petites fonctions utiles (optionnelles) ---
def top_scores(limit: int = 10):
    with get_conn() as conn:
        cur = conn.execute("""
            SELECT id, started_at, grid_type, algo, score, steps, duration_ms
            FROM games
            ORDER BY score DESC, duration_ms ASC
            LIMIT ?
        """, (limit,))
        return cur.fetchall()


def avg_by_algo():
    with get_conn() as conn:
        cur = conn.execute("""
            SELECT algo, COUNT(*) as n, AVG(score) as avg_score, MAX(score) as max_score
            FROM games
            GROUP BY algo
            ORDER BY avg_score DESC
        """)
        return cur.fetchall()
