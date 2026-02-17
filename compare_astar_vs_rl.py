"""
Benchmark A* vs RL (Q-Learning) sur Snake, pour deux types de grilles :
- SIMPLE
- OBSTACLES (maze)

On a deux modèles RL selon la grille :
- models/q_table_simple.pkl  (entraîné sur grille SIMPLE)
- models/q_table_maze.pkl    (entraîné sur grille OBSTACLES)

Ce script compare A* vs RL en utilisant le modèle correspondant à la grille :
- Sur SIMPLE     : A* vs RL(simple_model)
- Sur OBSTACLES  : A* vs RL(maze_model)

Le script :
-----------
1) Lance N parties A* sur SIMPLE
2) Lance N parties RL sur SIMPLE avec le modèle SIMPLE
3) Lance N parties A* sur OBSTACLES
4) Lance N parties RL sur OBSTACLES avec le modèle MAZE
5) Écrit un CSV unique contenant toutes les runs
6) Calcule les scores moyens
7) Génère un graphique global (4 barres)

Fichiers générés :
-----------------
- logs/compare_all.csv
- plots/compare_all_mean_bar.png

Utilisation :
-------------
    python compare_astar_vs_rl.py

Prérequis :
-----------
- models/q_table_simple.pkl existe
- models/q_table_maze.pkl existe
- l'entraînement a généré les logs, mais ici on a juste besoin des modèles .pkl pour faire les comparaisons.
"""

import os
import csv
import statistics
import matplotlib.pyplot as plt

from game.environment import Environment
from game.settings import GridType
from ai.q_learning import QLearningAgent


# ==================================================
# Configuration
# ==================================================
N_GAMES = 50
MAX_STEPS = 5000

# Deux modèles (selon la grille)
MODEL_SIMPLE = "q_table_simple.pkl"
MODEL_MAZE = "q_table_maze.pkl"

# Sorties
CSV_PATH = "logs/compare_all.csv"
PLOT_PATH = "plots/compare_all_mean_bar.png"


def rl_action_to_dir(action_idx: int, dx: int, dy: int):
    """
    Convertit une action RL relative en direction absolue (dx, dy).

    Actions relatives :
    ------------------
    0 = gauche
    1 = tout droit
    2 = droite

    Parameters
    ----------
    action_idx : int
        0, 1 ou 2
    dx, dy : int
        Direction actuelle du snake

    Returns
    -------
    (int, int)
        Nouvelle direction absolue (dx, dy)
    """
    if action_idx == 0:
        return (dy, -dx)      # tourner à gauche
    if action_idx == 1:
        return (dx, dy)       # tout droit
    return (-dy, dx)          # tourner à droite


def compute_state_128(env: Environment) -> int:
    """
    Encode l'état du jeu en 128 états (0..127), comme dans RLEnvironment.get_state().

    Bits / features (7 bits) :
    --------------------------
    Danger :
    - danger_front (1)
    - danger_left  (2)
    - danger_right (4)

    Nourriture relative :
    - food_left    (8)
    - food_right   (16)
    - food_front   (32)
    - food_back    (64)

    Parameters
    ----------
    env : Environment
        Environnement du jeu Snake.

    Returns
    -------
    int
        État encodé (0..127)
    """
    head_x, head_y = env.snake.position()
    dx, dy = env.snake.get_direction()

    # Positions relatives
    p_front = (head_x + dx, head_y + dy)
    p_left = (head_x + dy, head_y - dx)
    p_right = (head_x - dy, head_y + dx)

    # Danger = mur ou corps
    danger_front = 1 if (env.walls.is_wall(p_front) or p_front in env.snake.body) else 0
    danger_left = 1 if (env.walls.is_wall(p_left) or p_left in env.snake.body) else 0
    danger_right = 1 if (env.walls.is_wall(p_right) or p_right in env.snake.body) else 0

    # Vecteur vers la nourriture
    fx, fy = env.food.position()
    vx, vy = (fx - head_x, fy - head_y)

    # Devant/derrière
    front_dot = vx * dx + vy * dy
    # Gauche/droite (left vector = (dy, -dx))
    left_dot = vx * dy + vy * (-dx)

    food_front = 1 if front_dot > 0 else 0
    food_back = 1 if front_dot < 0 else 0
    food_left = 1 if left_dot > 0 else 0
    food_right = 1 if left_dot < 0 else 0

    return (
        danger_front * 1 +
        danger_left * 2 +
        danger_right * 4 +
        food_left * 8 +
        food_right * 16 +
        food_front * 32 +
        food_back * 64
    )
    

def run_astar_game(grid_type: GridType):
    """
    Lance une partie en mode A*

    Parameters
    ----------
    grid_type : GridType
        Type de grille (SIMPLE / OBSTACLES)

    Returns
    -------
    (score, steps, reason) : (int, int, str)
        score  : score final de la partie
        steps  : nombre de steps effectués
        reason : "done" si game over, "max_steps" si limite atteinte
    """
    env = Environment(grid_type=grid_type)
    env.started = True
    env.auto_mode = True

    steps = 0
    while (not env.done) and (steps < MAX_STEPS):
        env.step()  # A* calcule le mouvement
        steps += 1

    reason = "max_steps" if steps >= MAX_STEPS else "done"
    return env.score, steps, reason


def run_rl_game(grid_type: GridType, agent: QLearningAgent):
    """
    Lance une partie contrôlée par RL (Q-table) en exploitation pure.

    Parameters
    ----------
    grid_type : GridType
        Type de grille (SIMPLE | OBSTACLES)

    agent : QLearningAgent
        Agent RL (modèle déjà chargé)

    Returns
    -------
    (score, steps, reason) : (int, int, str)
        score final, nombre de steps, et raison de fin
    """
    env = Environment(grid_type=grid_type)
    env.started = True
    env.auto_mode = False

    steps = 0
    while (not env.done) and (steps < MAX_STEPS):
        state = compute_state_128(env)
        action_idx = agent.choose_action(state)

        dx, dy = env.snake.get_direction()
        ndx, ndy = rl_action_to_dir(action_idx, dx, dy)

        env.step((ndx, ndy))
        steps += 1

    reason = "max_steps" if steps >= MAX_STEPS else "done"
    return env.score, steps, reason


def load_agent(model_name: str) -> QLearningAgent | None:
    """
    Crée un agent en exploitation pure et charge une Q-table.

    Parameters
    ----------
    model_name : str
        Nom du fichier .pkl dans models/

    Returns
    -------
    QLearningAgent | None
        Agent prêt si succès, sinon None.
    """
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)
    if not agent.load(model_name):
        return None
    return agent


def main():
    """
    Point d'entrée du benchmark.

    1) Charge les 2 modèles (simple + maze)
    2) Lance N parties pour chaque combinaison :
       - SIMPLE : A* et RL(simple)
       - OBSTACLES : A* et RL(maze)
    3) Sauvegarde toutes les runs dans un CSV
    4) Affiche les moyennes
    5) Génère un bar chart global (4 barres)
    """
    os.makedirs("logs", exist_ok=True)
    os.makedirs("plots", exist_ok=True)

    # ==================================================
    # Charger les agents RL selon la grille
    # ==================================================
    agent_simple = load_agent(MODEL_SIMPLE)
    if agent_simple is None:
        print(f"Modèle RL SIMPLE introuvable: models/{MODEL_SIMPLE}")
        return

    agent_maze = load_agent(MODEL_MAZE)
    if agent_maze is None:
        print(f"Modèle RL MAZE introuvable: models/{MODEL_MAZE}")
        return

    # Collecteurs pour scores (pour moyennes)
    results = {
        ("SIMPLE", "A*"): [],
        ("SIMPLE", "RL"): [],
        ("OBSTACLES", "A*"): [],
        ("OBSTACLES", "RL"): [],
    }

    # ==================================================
    # Génération CSV
    # ==================================================
    with open(CSV_PATH, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "grid", "algo", "game_idx",
            "score", "steps", "end_reason",
            "model_used"
        ])

        # --- SIMPLE : A* vs RL(simple_model) ---
        for i in range(1, N_GAMES + 1):
            score, steps, reason = run_astar_game(GridType.SIMPLE)
            results[("SIMPLE", "A*")].append(score)
            w.writerow(["SIMPLE", "A*", i, score, steps, reason, "A*"])

        for i in range(1, N_GAMES + 1):
            score, steps, reason = run_rl_game(GridType.SIMPLE, agent_simple)
            results[("SIMPLE", "RL")].append(score)
            w.writerow(["SIMPLE", "RL", i, score, steps, reason, MODEL_SIMPLE])

        # --- OBSTACLES : A* vs RL(maze_model) ---
        for i in range(1, N_GAMES + 1):
            score, steps, reason = run_astar_game(GridType.OBSTACLES)
            results[("OBSTACLES", "A*")].append(score)
            w.writerow(["OBSTACLES", "A*", i, score, steps, reason, "A*"])

        for i in range(1, N_GAMES + 1):
            score, steps, reason = run_rl_game(GridType.OBSTACLES, agent_maze)
            results[("OBSTACLES", "RL")].append(score)
            w.writerow(["OBSTACLES", "RL", i, score, steps, reason, MODEL_MAZE])

    print(f"CSV généré: {CSV_PATH}")

    # ==================================================
    # Statistiques
    # ==================================================
    mean_simple_astar = statistics.mean(results[("SIMPLE", "A*")])
    mean_simple_rl = statistics.mean(results[("SIMPLE", "RL")])
    mean_obs_astar = statistics.mean(results[("OBSTACLES", "A*")])
    mean_obs_rl = statistics.mean(results[("OBSTACLES", "RL")])

    print(f"SIMPLE    | A* avg={mean_simple_astar:.2f} | RL(simple) avg={mean_simple_rl:.2f}")
    print(f"OBSTACLES | A* avg={mean_obs_astar:.2f} | RL(maze)   avg={mean_obs_rl:.2f}")

    # ==================================================
    # Graphe global (4 barres)
    # ==================================================
    labels = ["SIMPLE A*", "SIMPLE RL", "OBSTACLES A*", "OBSTACLES RL"]
    means = [mean_simple_astar, mean_simple_rl, mean_obs_astar, mean_obs_rl]

    fig = plt.figure()
    plt.bar(labels, means)
    plt.title(f"Comparaison scores moyens (n={N_GAMES} parties par algo/grille)")
    plt.ylabel("Score moyen")
    plt.grid(True, axis="y", alpha=0.25)
    fig.savefig(PLOT_PATH, dpi=160, bbox_inches="tight")
    plt.close(fig)

    print(f"Graphe global: {PLOT_PATH}")


if __name__ == "__main__":
    main()
