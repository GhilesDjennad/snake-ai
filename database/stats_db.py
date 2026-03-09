"""
Module de gestion des statistiques de jeu via SQLite.

Rôle :
------
Ce module centralise tout ce qui concerne :
- l'initialisation de la base de données ;
- l'enregistrement des parties ;
- la fermeture des sessions de jeu ;
- la récupération de statistiques globales ;
- la récupération des parties récentes pour l'interface.

Base utilisée :
---------------
database/saves.db

Table principale :
------------------
games
    - id            : identifiant unique de la partie
    - started_at    : date/heure de début
    - finished_at   : date/heure de fin
    - grid_type     : type de grille (SIMPLE / OBSTACLES)
    - algo          : algorithme utilisé (MANUAL / A* / RL)
    - score         : score final
    - steps         : nombre d'étapes effectuées
    - duration_ms   : durée totale de la partie en millisecondes

Utilisation typique :
---------------------
session = start_game("SIMPLE", "RL")

# ... la partie se déroule ...

end_game(session, final_score=10, steps=120)

summary = get_stats_summary()
recent  = get_recent_games()
"""

import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Tuple


# =============================================================================
# Configuration
# =============================================================================

# Chemin vers le fichier de base de données SQLite.
DB_PATH = "database/saves.db"


# =============================================================================
# Connexion / initialisation
# =============================================================================

def get_conn() -> sqlite3.Connection:
    """
    Crée et retourne une connexion SQLite prête à l'emploi.

    Cette fonction :
    - crée le dossier `database/` s'il n'existe pas ;
    - active les contraintes de clé étrangère ;
    - active le mode WAL pour améliorer les performances.

    Returns
    -------
    sqlite3.Connection
        Connexion SQLite ouverte.
    """
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    # Activation des options utiles de SQLite.
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")

    return conn


def init_db():
    """
    Initialise la base de données si nécessaire.

    Cette fonction crée :
    - la table `games` si elle n'existe pas ;
    - les index utiles pour accélérer les requêtes.
    """
    with get_conn() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            started_at TEXT NOT NULL,
            finished_at TEXT,
            grid_type TEXT NOT NULL,
            algo TEXT NOT NULL,
            score INTEGER NOT NULL DEFAULT 0,
            steps INTEGER NOT NULL DEFAULT 0,
            duration_ms INTEGER NOT NULL DEFAULT 0
        );
        """)

        # Index pour accélérer les tris et filtres les plus courants.
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_games_started_at ON games(started_at);"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_games_algo ON games(algo);"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_games_grid_algo ON games(grid_type, algo);"
        )


# =============================================================================
# Représentation d'une session de jeu
# =============================================================================

@dataclass
class GameSession:
    """
    Représente une session de jeu en cours.

    Attributes
    ----------
    started_at : datetime
        Date et heure de début de la partie.

    grid_type : str
        Type de grille utilisé (ex. SIMPLE, OBSTACLES).

    algo : str
        Algorithme ou mode actif à enregistrer en base
        (MANUAL, A*, RL).

    game_id : int | None
        Identifiant de la ligne correspondante dans la base.

    steps : int
        Nombre d'étapes effectuées pendant la partie.

    score : int
        Score courant ou final de la partie.
    """
    started_at: datetime
    grid_type: str
    algo: str
    game_id: Optional[int] = None
    steps: int = 0
    score: int = 0


# =============================================================================
# Enregistrement des parties
# =============================================================================

def start_game(grid_type: str, algo: str) -> GameSession:
    """
    Démarre une nouvelle partie et crée immédiatement une ligne en base.

    Parameters
    ----------
    grid_type : str
        Type de grille utilisé pour cette partie.

    algo : str
        Mode initial de la partie (MANUAL, A*, RL).

    Returns
    -------
    GameSession
        Objet représentant la session active.
    """
    init_db()
    started = datetime.now()

    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO games(started_at, grid_type, algo, score, steps, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?)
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
    Termine une partie et met à jour ses statistiques finales.

    Important :
    -----------
    Le champ `algo` est mis à jour à la fin avec `session.algo`.
    Cela permet d'enregistrer le dernier mode réellement actif à la fin
    de la partie, et non uniquement le mode initial.

    Parameters
    ----------
    session : GameSession
        Session à clôturer.

    final_score : int
        Score final obtenu.

    steps : int
        Nombre total d'actions effectuées.
    """
    finished = datetime.now()
    duration_ms = int((finished - session.started_at).total_seconds() * 1000)

    with get_conn() as conn:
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


# =============================================================================
# Fonctions d'analyse / statistiques
# =============================================================================

def top_scores(limit: int = 10) -> List[Tuple]:
    """
    Retourne les meilleures parties enregistrées.

    Tri :
    -----
    - score décroissant ;
    - durée croissante à score égal.

    Parameters
    ----------
    limit : int, default=10
        Nombre maximum de résultats renvoyés.

    Returns
    -------
    list[tuple]
        Lignes SQL brutes.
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
    Calcule des statistiques moyennes par algorithme.

    Returns
    -------
    list[tuple]
        Liste de tuples :
        (algo, nombre_parties, score_moyen, score_max)
    """
    with get_conn() as conn:
        cur = conn.execute("""
            SELECT algo,
                   COUNT(*) AS n,
                   AVG(score) AS avg_score,
                   MAX(score) AS max_score
            FROM games
            GROUP BY algo
            ORDER BY avg_score DESC
        """)
        return cur.fetchall()


# =============================================================================
# Helpers pour l'interface
# =============================================================================

def get_stats_summary() -> dict:
    """
    Retourne un résumé statistique structuré pour l'interface.

    Format retourné :
    -----------------
    {
        "A*": {
            "Runs": ...,
            "Success Rate": ...,
            "Avg Steps": ...,
            "Avg Time": ...,
            "Avg Score": ...
        },
        "RL": {
            "Runs": ...,
            "Success Rate": ...,
            "Avg Steps": ...,
            "Avg Time": ...,
            "Avg Score": ...
        }
    }

    Remarque :
    ----------
    Cette structure est volontairement compatible avec `ui.stats_screen`,
    qui attend un dictionnaire avec les clés `"A*"` et `"RL"`.

    Returns
    -------
    dict
        Dictionnaire des statistiques formatées pour l'UI.
    """
    with get_conn() as conn:
        cur = conn.execute("""
            SELECT
                algo,
                COUNT(*) AS runs,
                SUM(CASE WHEN score > 0 THEN 1 ELSE 0 END) AS successes,
                AVG(score) AS avg_score,
                AVG(steps) AS avg_steps,
                AVG(duration_ms) AS avg_duration_ms
            FROM games
            WHERE algo IN ('A*', 'RL')
            GROUP BY algo
        """)
        rows = cur.fetchall()

    result = {}

    for algo, runs, successes, avg_score, avg_steps, avg_duration_ms in rows:
        runs = int(runs or 0)
        successes = int(successes or 0)
        avg_score = float(avg_score or 0.0)
        avg_steps = float(avg_steps or 0.0)
        avg_duration_ms = float(avg_duration_ms or 0.0)

        success_rate = 0.0
        if runs > 0:
            success_rate = (successes / runs) * 100.0

        # Conversion en secondes pour affichage plus lisible.
        avg_time_seconds = avg_duration_ms / 1000.0

        result[algo] = {
            "Runs": runs,
            "Success Rate": f"{success_rate:.1f}%",
            "Avg Steps": f"{avg_steps:.1f}",
            "Avg Time": f"{avg_time_seconds:.2f}s",
            "Avg Score": f"{avg_score:.1f}",
        }

    # On garantit toujours la présence des deux clés attendues par l'UI.
    if "A*" not in result:
        result["A*"] = {}

    if "RL" not in result:
        result["RL"] = {}

    return result


def get_recent_games(limit: Optional[int] = None) -> List[dict]:
    """
    Retourne les parties les plus récentes sous forme de dictionnaires.

    Si `limit` vaut None, toutes les lignes sont renvoyées.
    C'est utile pour alimenter un tableau scrollable côté interface.

    Les champs retournés sont adaptés à l'UI :
    - episode
    - algo
    - status
    - steps
    - time
    - score
    - explored
    - id
    - grid_type
    - started_at
    - finished_at

    Notes :
    -------
    - `status` est dérivé ici simplement :
        score > 0  -> "OK"
        sinon      -> "KO"
    - `time` est calculé à partir de `duration_ms`
    - `explored` n'existe pas réellement dans la base actuelle ;
      on renvoie donc "—" pour conserver la compatibilité UI.

    Parameters
    ----------
    limit : int | None, default=None
        Nombre maximum de lignes à récupérer.

    Returns
    -------
    list[dict]
        Liste de dictionnaires prêts pour l'affichage.
    """
    with get_conn() as conn:
        if limit is None:
            cur = conn.execute("""
                SELECT id, algo, score, steps, grid_type, started_at, finished_at, duration_ms
                FROM games
                ORDER BY id DESC
            """)
        else:
            cur = conn.execute("""
                SELECT id, algo, score, steps, grid_type, started_at, finished_at, duration_ms
                FROM games
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))

        rows = cur.fetchall()

    result = []

    for r in rows:
        game_id = r[0]
        algo = r[1]
        score = r[2]
        steps = r[3]
        grid_type = r[4]
        started_at = r[5]
        finished_at = r[6]
        duration_ms = r[7] or 0

        # Statut simple compatible avec l'affichage actuel.
        status = "OK" if (score or 0) > 0 else "KO"

        # Temps formaté en secondes pour le tableau.
        time_str = f"{duration_ms / 1000:.2f}s"

        result.append({
            "episode": game_id,
            "algo": algo,
            "status": status,
            "steps": steps,
            "time": time_str,
            "score": score,
            "explored": "—",
            "id": game_id,
            "grid_type": grid_type,
            "started_at": started_at,
            "finished_at": finished_at,
        })

    return result