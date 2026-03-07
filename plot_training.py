"""
Génération de graphes d'entraînement RL (Q-Learning) à partir des logs CSV.

Objectif :
----------
Ce script lit les fichiers CSV produits par `train_rl.py` et génère des graphes
dans le dossier `plots/`.

Le script génère :
-----------------
1) Des graphes séparés pour chaque grille (simple | maze)
2) Des graphes comparatifs (simple vs maze) sur les métriques principales

Fichiers attendus (par défaut) :
--------------------------------
- logs/rl_train_simple.csv
- logs/rl_train_maze.csv

Sortie :
--------
- plots/simple_*.png
- plots/maze_*.png
- plots/compare_*.png

Utilisation :
------------
    python plot_training.py
"""

import os
import csv
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import List, Optional


# ==================================================
# Configuration
# ==================================================
LOG_SIMPLE = "logs/rl_train_simple.csv"
LOG_MAZE = "logs/rl_train_maze.csv"
OUT_DIR = "plots"


@dataclass
class TrainingLog:
    """Structure pratique pour manipuler les colonnes d'un log d'entraînement."""
    episodes: List[int]
    scores: List[float]
    total_rewards: List[float]
    steps: List[float]
    epsilons: List[float]
    avg100: List[float]
    q_states: List[float]


def read_csv(path: str) -> TrainingLog:
    """
    Lit un fichier CSV de log d'entraînement et retourne ses séries.

    Le CSV doit contenir les colonnes :
    - episode
    - score
    - total_reward
    - steps
    - epsilon
    - avg_score_100
    - q_states

    Parameters
    ----------
    path : str
        Chemin du fichier CSV.

    Returns
    -------
    TrainingLog
        Les séries extraites du fichier.
    """
    episodes: List[int] = []
    scores: List[float] = []
    total_rewards: List[float] = []
    steps: List[float] = []
    epsilons: List[float] = []
    avg100: List[float] = []
    q_states: List[float] = []

    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            episodes.append(int(row["episode"]))
            scores.append(float(row["score"]))
            total_rewards.append(float(row["total_reward"]))
            steps.append(float(row["steps"]))
            epsilons.append(float(row["epsilon"]))
            avg100.append(float(row["avg_score_100"]))
            q_states.append(float(row["q_states"]))

    return TrainingLog(
        episodes=episodes,
        scores=scores,
        total_rewards=total_rewards,
        steps=steps,
        epsilons=epsilons,
        avg100=avg100,
        q_states=q_states
    )


def save_plot(fig, filename: str):
    """
    Sauvegarde une figure matplotlib dans le dossier OUT_DIR.

    Parameters
    ----------
    fig : matplotlib.figure.Figure
        Figure à sauvegarder.

    filename : str
        Nom du fichier image (ex: "simple_score.png")
    """
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, filename)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    print(f"Saved: {path}")


def moving_avg(data: List[float], window: int = 100) -> List[float]:
    """Retourne la moyenne glissante de *data* sur *window* épisodes."""
    if window <= 1 or len(data) == 0:
        return data.copy()
    ma = []
    cum = 0.0
    for i, v in enumerate(data):
        cum += v
        if i >= window:
            cum -= data[i - window]
            ma.append(cum / window)
        else:
            ma.append(cum / (i + 1))
    return ma


def plot_line(x, y, title: str, xlabel: str, ylabel: str, filename: str, ma: List[float] | None = None, ma_label: str = ""):
    """
    Trace une courbe simple et la sauvegarde. Optionnellement ajoute une
    moyenne mobile.
    """
    fig = plt.figure()
    plt.plot(x, y, label=ylabel)
    if ma is not None:
        plt.plot(x, ma, linestyle='--', label=ma_label or f"{ylabel} MA")
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.grid(True, alpha=0.25)
    if ma is not None:
        plt.legend()
    save_plot(fig, filename)
    plt.close(fig)


def plot_compare(
    x1, y1, label1: str,
    x2, y2, label2: str,
    title: str, xlabel: str, ylabel: str,
    filename: str
):
    """
    Trace deux courbes sur le même graphe pour comparaison.

    Parameters
    ----------
    x1, y1 : list
        Série 1 (ex: simple)
    label1 : str
        Label légende de la série 1
    x2, y2 : list
        Série 2 (ex: maze)
    label2 : str
        Label légende de la série 2
    title, xlabel, ylabel : str
        Informations du graphe
    filename : str
        Nom du fichier de sortie
    """
    fig = plt.figure()
    plt.plot(x1, y1, label=label1)
    plt.plot(x2, y2, label=label2)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.grid(True, alpha=0.25)
    plt.legend()
    save_plot(fig, filename)
    plt.close(fig)


def maybe_load(path: str) -> Optional[TrainingLog]:
    """
    Charge un log si le fichier existe, sinon retourne None.
    """
    if not os.path.exists(path):
        return None
    return read_csv(path)


def main():
    """
    Point d'entrée :
    - charge les 2 logs si disponibles
    - génère graphes par grille
    - génère graphes comparatifs si les deux sont présents
    """
    simple = maybe_load(LOG_SIMPLE)
    maze = maybe_load(LOG_MAZE)

    if simple is None and maze is None:
        print("Aucun log trouvé.")
        print(f"Attendus : {LOG_SIMPLE} et/ou {LOG_MAZE}")
        print("Lance d'abord: python train_rl.py --grid simple|maze|both")
        return

    # ==================================================
    # Graphes individuels
    # ==================================================
    def per_grid(prefix: str, log: TrainingLog):
        # calculer moyennes mobiles utiles
        ma_score = moving_avg(log.scores, window=100)
        ma_steps = moving_avg(log.steps, window=100)
        ma_reward = moving_avg(log.total_rewards, window=100)

        # figure unique avec sous‑graphiques pour les principales métriques
        fig, axes = plt.subplots(3, 2, figsize=(12, 10), sharex=True)
        axes = axes.flatten()

        axes[0].plot(log.episodes, log.scores, label="Score")
        axes[0].plot(log.episodes, ma_score, linestyle='--', label="Score MA100")
        axes[0].set_title(f"{prefix.upper()} - Score")
        axes[0].legend()
        axes[0].grid(True, alpha=0.25)

        axes[1].plot(log.episodes, log.avg100, color='orange')
        axes[1].set_title(f"{prefix.upper()} - Avg Score (100)")
        axes[1].grid(True, alpha=0.25)

        axes[2].plot(log.episodes, log.total_rewards, label="Reward")
        axes[2].plot(log.episodes, ma_reward, linestyle='--', label="Reward MA100")
        axes[2].set_title(f"{prefix.upper()} - Total Reward")
        axes[2].legend()
        axes[2].grid(True, alpha=0.25)

        axes[3].plot(log.episodes, log.epsilons)
        axes[3].set_title(f"{prefix.upper()} - Epsilon")
        axes[3].grid(True, alpha=0.25)

        axes[4].plot(log.episodes, log.steps, label="Steps")
        axes[4].plot(log.episodes, ma_steps, linestyle='--', label="Steps MA100")
        axes[4].set_title(f"{prefix.upper()} - Steps")
        axes[4].legend()
        axes[4].grid(True, alpha=0.25)

        axes[5].plot(log.episodes, log.q_states)
        axes[5].set_title(f"{prefix.upper()} - Q States")
        axes[5].grid(True, alpha=0.25)

        for ax in axes[4:6]:
            ax.set_xlabel("Episode")

        fig.tight_layout()
        save_plot(fig, f"{prefix}_all_metrics.png")
        plt.close(fig)

        # сохранить индивидуальные courbes si besoin (anciennes méthodes)
        plot_line(
            log.episodes, log.epsilons,
            f"RL Training ({prefix.upper()}) - Epsilon (exploration)",
            "Episode", "Epsilon",
            f"{prefix}_04_epsilon.png"
        )
        plot_line(
            log.episodes, log.q_states,
            f"RL Training ({prefix.upper()}) - Nombre d'états dans la Q-table",
            "Episode", "Q States",
            f"{prefix}_06_q_states.png"
        )

    if simple is not None:
        per_grid("simple", simple)

    if maze is not None:
        per_grid("maze", maze)

    # ==================================================
    # Graphes comparatifs (si les deux logs existent)
    # ==================================================
    if simple is not None and maze is not None:
        # also plot moving averages for each metric
        ma_simple_score = moving_avg(simple.scores, 100)
        ma_maze_score = moving_avg(maze.scores, 100)

        plot_compare(
            simple.episodes, simple.avg100, "Simple",
            maze.episodes, maze.avg100, "Maze",
            "Comparison - Avg Score (100) : Simple vs Maze",
            "Episode", "Avg Score (100)",
            "compare_01_avg100.png"
        )

        plot_compare(
            simple.episodes, simple.total_rewards, "Simple",
            maze.episodes, maze.total_rewards, "Maze",
            "Comparison - Total Reward : Simple vs Maze",
            "Episode", "Total Reward",
            "compare_02_total_reward.png"
        )

        plot_compare(
            simple.episodes, simple.q_states, "Simple",
            maze.episodes, maze.q_states, "Maze",
            "Comparison - Q-table size : Simple vs Maze",
            "Episode", "Q States",
            "compare_03_q_states.png"
        )

        plot_compare(
            simple.episodes, simple.steps, "Simple",
            maze.episodes, maze.steps, "Maze",
            "Comparison - Steps per episode : Simple vs Maze",
            "Episode", "Steps",
            "compare_04_steps.png"
        )

    print("\nGraphes générés dans le dossier: plots/")


if __name__ == "__main__":
    main()
