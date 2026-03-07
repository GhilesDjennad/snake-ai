"""
Module de gestion des statistiques de jeu via une base de données SQLite.

Rôle :
------
Ce module permet de :
- enregistrer les parties jouées (score, durée, algo utilisé…)
- suivre les performances (RL vs A* vs Manuel)
- récupérer des statistiques (top scores, moyennes…)

Base de données :
-----------------
Fichier SQLite : database/saves.db

Table principale : games
Colonnes :
- id            : identifiant unique
- started_at    : date/heure de début
- finished_at   : date/heure de fin
- grid_type     : type de grille (SIMPLE | OBSTACLES)
- algo          : algorithme utilisé (MANUAL | A* | RL)
- score         : score final
- steps         : nombre d'actions effectuées
- duration_ms   : durée de la partie en millisecondes

Utilisation typique :
--------------------
session = start_game("SIMPLE", "RL")

# pendant le jeu...
end_game(session, final_score=10, steps=120)

scores = top_scores()
stats = avg_by_algo()
"""

import sqlite3
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Tuple
import os

# Chemin du fichier SQLite
DB_PATH = "database/saves.db"


def get_conn() -> sqlite3.Connection:
    """
    Crée et retourne une connexion à la base SQLite.

    Actions effectuées :
    -------------------
    - Crée le dossier database/ si nécessaire
    - Active les contraintes de clé étrangère
    - Active le mode WAL pour de meilleures performances en lecture/écriture concurrentes

    Returns
    -------
    sqlite3.Connection
        Connexion prête à l'emploi
    """
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    # Activation des contraintes et optimisations
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")

    return conn


def init_db():
    """
    Initialise la base de données si elle n'existe pas.

    Crée :
    - la table games
    - les index pour optimiser les requêtes
    """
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

        # Index pour accélérer les recherches
        conn.execute("CREATE INDEX IF NOT EXISTS idx_games_started_at ON games(started_at);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_games_algo ON games(algo);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_games_grid_algo ON games(grid_type, algo);")


@dataclass
class GameSession:
    """
    Représente une session de jeu en cours.

    Attributes
    ----------
    started_at : datetime
        Moment de début de la partie

    grid_type : str
        Type de grille (SIMPLE / OBSTACLES)

    algo : str
        Algorithme utilisé (MANUAL / A* / RL)

    game_id : int | None
        ID dans la base de données

    steps : int
        Nombre d'actions effectuées

    score : int
        Score courant
    """
    started_at: datetime
    grid_type: str
    algo: str
    game_id: Optional[int] = None
    steps: int = 0
    score: int = 0


def start_game(grid_type: str, algo: str) -> GameSession:
    """
    Démarre une nouvelle partie et l'enregistre en base.

    Parameters
    ----------
    grid_type : str
        Type de grille

    algo : str
        Algorithme utilisé

    Returns
    -------
    GameSession
        Objet représentant la session active
    """
    init_db()
    started = datetime.now()

    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO games(started_at, grid_type, algo, score, steps, duration_ms)
            VALUES(?,?,?,?,?,?)
            """,
            (started.isoformat(timespec="seconds"), grid_type, algo, 0, 0, 0)
        )
        game_id = cur.lastrowid

    return GameSession(
        started_at=started,
        grid_type=grid_type,
        algo=algo,
        game_id=game_id
    )


def end_game(session: GameSession, final_score: int, steps: int):
    """
    Termine une partie et met à jour ses statistiques.

    Parameters
    ----------
    session : GameSession
        Session en cours

    final_score : int
        Score final obtenu

    steps : int
        Nombre total d'actions effectuées
    """
    finished = datetime.now()

    # Calcul de la durée en millisecondes
    duration_ms = int((finished - session.started_at).total_seconds() * 1000)

    with get_conn() as conn:
        # Nous mettons à jour non seulement l'heure/score/steps/durée,
        # mais aussi le champ `algo` afin de refléter l'algorithme actif à
        # la fin de la partie. Le `session.algo` est donc la valeur
        # persistée, ce qui corrige le bug où la base conservait toujours
        # l'algorithme initial.
        conn.execute("""
            UPDATE games
            SET finished_at = ?, score = ?, steps = ?, duration_ms = ?, algo = ?
            WHERE id = ?
        """, (
            finished.isoformat(timespec="seconds"),
            int(final_score),
            int(steps),
            duration_ms,
            session.algo,
            session.game_id
        ))


# ==================================================
# Fonctions utilitaires (analyse / stats)
# ==================================================

def top_scores(limit: int = 10) -> List[Tuple]:
    """
    Retourne les meilleures parties.

    Tri :
    -----
    - score décroissant
    - durée croissante (plus rapide = meilleur)

    Parameters
    ----------
    limit : int
        Nombre de résultats

    Returns
    -------
    list[tuple]
        Liste des lignes SQL
    """
    with get_conn() as conn:
        cur = conn.execute("""
            SELECT id, started_at, grid_type, algo, score, steps, duration_ms
            FROM games
            ORDER BY score DESC, duration_ms ASC
            LIMIT ?
        """, (limit,))
        return cur.fetchall()


def avg_by_algo() -> List[Tuple]:
    """
    Calcule les statistiques moyennes par algorithme.

    Returns
    -------
    list[tuple]
        (algo, nombre_parties, score_moyen, score_max)
    """
    with get_conn() as conn:
        cur = conn.execute("""
            SELECT algo,
                   COUNT(*) as n,
                   AVG(score) as avg_score,
                   MAX(score) as max_score
            FROM games
            GROUP BY algo
            ORDER BY avg_score DESC
        """)
        return cur.fetchall()


# ---------------------------------------------------------------------------
# new helper functions for UI
# ---------------------------------------------------------------------------

def get_stats_summary() -> Tuple[dict, dict]:
    """
    Retourne des statistiques agrégées pour les algorithmes A* et RL.

    Returns
    -------
    tuple
        (dict_astar, dict_rl) où chaque dict contient les clés :
        'runs', 'successes', 'avg_score', 'avg_steps'.
        Les valeurs sont numériques (int/float) ou 0 si aucune donnée.
    """
    with get_conn() as conn:
        cur = conn.execute("""
            SELECT algo,
                   COUNT(*) as runs,
                   SUM(CASE WHEN score > 0 THEN 1 ELSE 0 END) as successes,
                   AVG(score) as avg_score,
                   AVG(steps) as avg_steps
            FROM games
            WHERE algo IN ('A*','RL')
            GROUP BY algo
        """)
        rows = cur.fetchall()

    data = {}
    for algo, runs, succ, avg_score, avg_steps in rows:
        data[algo] = {
            'runs': runs or 0,
            'successes': succ or 0,
            'avg_score': avg_score or 0.0,
            'avg_steps': avg_steps or 0.0,
        }
    return data.get('A*', {}), data.get('RL', {})


def get_recent_games(limit: int = 12) -> List[dict]:
    """
    Retourne les parties les plus récentes sous forme de dictionnaires.

    Parameters
    ----------
    limit : int
        Nombre maximum de lignes renvoyées.

    Returns
    -------
    list[dict]
        Chaque dict contient : id, algo, score, steps, grid_type, started_at, finished_at
    """
    with get_conn() as conn:
        cur = conn.execute("""
            SELECT id, algo, score, steps, grid_type, started_at, finished_at
            FROM games
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))
        rows = cur.fetchall()

    result = []
    for r in rows:
        result.append({
            'id': r[0],
            'algo': r[1],
            'score': r[2],
            'steps': r[3],
            'grid_type': r[4],
            'started_at': r[5],
            'finished_at': r[6],
        })
    return result
