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
3) Un tableau de bord récapitulatif (dashboard)

Sortie :
--------
- plots/simple_*.png
- plots/maze_*.png
- plots/compare_*.png
- plots/dashboard.png

Utilisation :
------------
    python plot_training.py
"""

import os
import csv
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

LOG_SIMPLE = "logs/rl_train_simple.csv"
LOG_MAZE = "logs/rl_train_maze.csv"
OUT_DIR = "plots"

COLOR_SIMPLE = "#4A90D9"
COLOR_MAZE   = "#E87040"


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


def plot_line(x, y, title: str, xlabel: str, ylabel: str, filename: str, ma=None, ma_label: str = ""):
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


def plot_compare(x1, y1, label1, x2, y2, label2, title, xlabel, ylabel, filename):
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


def maybe_load(path: str):
    if not os.path.exists(path):
        return None
    return read_csv(path)


# =============================================================================
# Dashboard récapitulatif
# =============================================================================

def plot_dashboard(simple, maze):
    """
    Génère un tableau de bord récapitulatif en 2x2 (plots/dashboard.png).

    Disposition :
    - Haut gauche  : Score par épisode
    - Haut droite  : Récompense totale par épisode
    - Bas gauche   : Étapes par épisode
    - Bas droite   : Décroissance Epsilon
    """
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    fig.patch.set_facecolor("#F4F6F9")
    fig.suptitle("RL Training — Tableau de bord",
                 fontsize=15, fontweight="bold", y=1.01, color="#222222")

    def styled_ax(ax, title, xlabel, ylabel):
        ax.set_facecolor("#F4F6F9")
        ax.set_title(title, fontweight="bold", fontsize=10, pad=8)
        ax.set_xlabel(xlabel, fontsize=9)
        ax.set_ylabel(ylabel, fontsize=9)
        ax.grid(True, linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # --- Haut gauche : Score ---
    ax = axes[0, 0]
    if simple:
        ax.plot(simple.episodes, simple.scores, color=COLOR_SIMPLE, linewidth=1.2, label="Simple")
    if maze:
        ax.plot(maze.episodes, maze.scores, color=COLOR_MAZE, linewidth=1.2, label="Maze")
    styled_ax(ax, "Score par épisode", "Épisode", "Score")
    ax.legend(framealpha=0.5, fontsize=8)

    # --- Haut droite : Récompense totale ---
    ax = axes[0, 1]
    if simple:
        ax.plot(simple.episodes, simple.total_rewards, color=COLOR_SIMPLE, linewidth=1.2, label="Simple")
    if maze:
        ax.plot(maze.episodes, maze.total_rewards, color=COLOR_MAZE, linewidth=1.2, label="Maze")
    styled_ax(ax, "Récompense totale par épisode", "Épisode", "Total Reward")
    ax.legend(framealpha=0.5, fontsize=8)

    # --- Bas gauche : Étapes ---
    ax = axes[1, 0]
    if simple:
        ax.plot(simple.episodes, simple.steps, color=COLOR_SIMPLE, linewidth=1.2, label="Simple")
    if maze:
        ax.plot(maze.episodes, maze.steps, color=COLOR_MAZE, linewidth=1.2, label="Maze")
    styled_ax(ax, "Étapes par épisode", "Épisode", "Steps")
    ax.legend(framealpha=0.5, fontsize=8)

    # --- Bas droite : Epsilon ---
    ax = axes[1, 1]
    if simple:
        ax.plot(simple.episodes, simple.epsilons, color=COLOR_SIMPLE, linewidth=1.5, label="Simple")
    if maze:
        ax.plot(maze.episodes, maze.epsilons, color=COLOR_MAZE, linewidth=1.5, label="Maze")
    styled_ax(ax, "Décroissance Epsilon", "Épisode", "Epsilon")
    ax.legend(framealpha=0.5, fontsize=8)

    ts = datetime.now().strftime("%d/%m/%Y %H:%M")
    fig.text(0.99, -0.01, f"Généré le {ts}", ha="right", va="bottom",
             fontsize=7, color="#AAAAAA")

    fig.tight_layout()
    save_plot(fig, "dashboard.png")
    plt.close(fig)


# =============================================================================
# Point d'entrée
# =============================================================================

def main():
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
        fig, axes = plt.subplots(3, 2, figsize=(12, 10), sharex=True)
        axes = axes.flatten()

        axes[0].plot(log.episodes, log.scores)
        axes[0].set_title(f"{prefix.upper()} - Score")
        axes[0].grid(True, alpha=0.25)

        axes[1].plot(log.episodes, log.avg100, color='orange')
        axes[1].set_title(f"{prefix.upper()} - Avg Score (100)")
        axes[1].grid(True, alpha=0.25)

        axes[2].plot(log.episodes, log.total_rewards)
        axes[2].set_title(f"{prefix.upper()} - Total Reward")
        axes[2].grid(True, alpha=0.25)

        axes[3].plot(log.episodes, log.epsilons)
        axes[3].set_title(f"{prefix.upper()} - Epsilon")
        axes[3].grid(True, alpha=0.25)

        axes[4].plot(log.episodes, log.steps)
        axes[4].set_title(f"{prefix.upper()} - Steps")
        axes[4].grid(True, alpha=0.25)

        axes[5].plot(log.episodes, log.q_states)
        axes[5].set_title(f"{prefix.upper()} - Q States")
        axes[5].grid(True, alpha=0.25)

        for ax in axes[4:6]:
            ax.set_xlabel("Episode")

        fig.tight_layout()
        save_plot(fig, f"{prefix}_all_metrics.png")
        plt.close(fig)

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

    # ==================================================
    # Dashboard récapitulatif
    # ==================================================
    plot_dashboard(simple, maze)

    print("\nGraphes générés dans le dossier: plots/")


if __name__ == "__main__":
    main()