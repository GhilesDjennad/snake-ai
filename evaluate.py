"""
Évalue A*, l'agent Q-Learning et un joueur aléatoire sur un grand nombre de parties.

Les parties se jouent sans affichage, avec les mêmes règles que dans le jeu :
- A*        : env.auto_mode = True. La partie s'arrête quand A* ne trouve plus
              de chemin vers la nourriture.
- RL        : la Q-table de models/ choisit chaque mouvement, sans exploration.
- Aléatoire : un virage au hasard à chaque pas, comme point de comparaison.

Une partie est aussi arrêtée après 1 000 pas sans manger, pour éviter
qu'un agent tourne en rond indéfiniment.

Chaque partie utilise sa propre graine aléatoire : les résultats sont
identiques d'une exécution à l'autre. Rien n'est écrit dans la base SQLite.

Usage :
-------
    python evaluate.py                # 500 parties par algorithme et par grille
    python evaluate.py --games 100    # plus rapide
"""

import argparse
import random
import statistics
from multiprocessing import Pool

from ai.rl_controller import RLController
from game.environment import Environment
from game.rl_environment import RLEnvironment
from game.settings import GridType

STUCK_LIMIT = 1000
GRIDS = {"Vide": GridType.SIMPLE, "Labyrinthe": GridType.OBSTACLES}
ALGOS = ["A*", "RL", "Aléatoire"]

# Une Q-table par grille, chargée une seule fois par processus.
_controllers = {}


def get_controller(grid_type: GridType) -> RLController:
    if grid_type not in _controllers:
        _controllers[grid_type] = RLController(grid_type)
    return _controllers[grid_type]


def play(job) -> tuple:
    """
    Joue une partie complète et retourne (grille, algorithme, score).

    Parameters
    ----------
    job : (str, str, int)
        Nom de la grille, nom de l'algorithme et graine aléatoire.
    """
    grid_name, algo, seed = job
    random.seed(seed)
    grid_type = GRIDS[grid_name]

    env = Environment(grid_type=grid_type)
    env.started = True

    if algo == "A*":
        env.auto_mode = True
    elif algo == "RL":
        controller = get_controller(grid_type)
        rl_env = RLEnvironment(grid_type=grid_type)
        rl_env.env = env  # l'agent observe la partie en cours

    steps_since_food = 0
    while not env.done and steps_since_food < STUCK_LIMIT:
        previous_score = env.score

        if algo == "A*":
            env.step()
        elif algo == "RL":
            env.step(controller.next_move(rl_env))
        else:
            dx, dy = env.snake.get_direction()
            env.step(random.choice([(dy, -dx), (dx, dy), (-dy, dx)]))

        steps_since_food = 0 if env.score > previous_score else steps_since_food + 1

    return grid_name, algo, env.score


def decimal(value: float) -> str:
    """Écrit un nombre à une décimale, avec une virgule."""
    return f"{value:.1f}".replace(".", ",")


def summarize(scores: list) -> str:
    """Formate une ligne du tableau : moyenne, marge à 95 %, médiane et maximum."""
    mean = statistics.mean(scores)
    margin = 1.96 * statistics.stdev(scores) / len(scores) ** 0.5
    median = f"{statistics.median(scores):g}".replace(".", ",")
    return f"{decimal(mean)} | ± {decimal(margin)} | {median} | {max(scores)}"


def main():
    parser = argparse.ArgumentParser(description="Compare A*, RL et le hasard sur de nombreuses parties.")
    parser.add_argument("--games", type=int, default=500, help="Parties par algorithme et par grille")
    args = parser.parse_args()

    jobs = [(grid, algo, seed) for grid in GRIDS for algo in ALGOS for seed in range(args.games)]
    print(f"{len(jobs)} parties en cours...")

    with Pool() as pool:
        results = pool.map(play, jobs, chunksize=8)

    print()
    print("| Grille | Algorithme | Score moyen | Marge (95 %) | Médiane | Maximum |")
    print("|---|---|---|---|---|---|")
    for grid in GRIDS:
        for algo in ALGOS:
            scores = [score for g, a, score in results if g == grid and a == algo]
            print(f"| {grid} | {algo} | {summarize(scores)} |")


if __name__ == "__main__":
    main()
