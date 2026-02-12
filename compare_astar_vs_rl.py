# compare_astar_vs_rl_all.py
# Lance 50 parties A* + 50 parties RL sur SIMPLE et OBSTACLES,
# écrit un seul CSV et génère 1 graphe global (4 barres).

import os
import csv
import statistics
import matplotlib.pyplot as plt

from game.environment import Environment
from game.settings import GridType
from ai.q_learning import QLearningAgent

N_GAMES = 50
MAX_STEPS = 5000
MODEL_NAME = "q_table_simple.pkl"  # dans models/
CSV_PATH = "logs/compare_all.csv"
PLOT_PATH = "plots/compare_all_mean_bar.png"


def rl_action_to_dir(action_idx: int, dx: int, dy: int):
    # 0=gauche, 1=tout droit, 2=droite
    if action_idx == 0:
        return (dy, -dx)
    if action_idx == 1:
        return (dx, dy)
    return (-dy, dx)


def compute_state_128(env: Environment) -> int:
    head_x, head_y = env.snake.position()
    dx, dy = env.snake.get_direction()

    # dangers relatifs
    p_front = (head_x + dx, head_y + dy)
    p_left = (head_x + dy, head_y - dx)
    p_right = (head_x - dy, head_y + dx)

    danger_front = 1 if (env.walls.is_wall(p_front) or p_front in env.snake.body) else 0
    danger_left = 1 if (env.walls.is_wall(p_left) or p_left in env.snake.body) else 0
    danger_right = 1 if (env.walls.is_wall(p_right) or p_right in env.snake.body) else 0

    # nourriture relative à la direction
    fx, fy = env.food.position()
    vx, vy = (fx - head_x, fy - head_y)

    front_dot = vx * dx + vy * dy
    left_dot = vx * dy + vy * (-dx)

    food_front = 1 if front_dot > 0 else 0
    food_back = 1 if front_dot < 0 else 0
    food_left = 1 if left_dot > 0 else 0
    food_right = 1 if left_dot < 0 else 0  # symétrique

    state = (
        danger_front * 1 +
        danger_left * 2 +
        danger_right * 4 +
        food_left * 8 +
        food_right * 16 +
        food_front * 32 +
        food_back * 64
    )
    return state


def run_astar_game(grid_type: GridType):
    env = Environment(grid_type=grid_type)
    env.started = True
    env.auto_mode = True

    steps = 0
    while (not env.done) and (steps < MAX_STEPS):
        env.step()  # A*
        steps += 1

    reason = "max_steps" if steps >= MAX_STEPS else "done"
    return env.score, steps, reason


def run_rl_game(grid_type: GridType, agent: QLearningAgent):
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


def main():
    os.makedirs("logs", exist_ok=True)
    os.makedirs("plots", exist_ok=True)

    # Charger agent RL (exploitation)
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)
    if not agent.load(MODEL_NAME):
        print(f"❌ Modèle RL introuvable: models/{MODEL_NAME}")
        return

    # Collecteurs pour le graphe global
    results = {
        ("SIMPLE", "A*"): [],
        ("SIMPLE", "RL"): [],
        ("OBSTACLES", "A*"): [],
        ("OBSTACLES", "RL"): [],
    }

    with open(CSV_PATH, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["grid", "algo", "game_idx", "score", "steps", "end_reason"])

        for grid_type, grid_label in [(GridType.SIMPLE, "SIMPLE"), (GridType.OBSTACLES, "OBSTACLES")]:
            # A*
            for i in range(1, N_GAMES + 1):
                score, steps, reason = run_astar_game(grid_type)
                results[(grid_label, "A*")].append(score)
                w.writerow([grid_label, "A*", i, score, steps, reason])

            # RL
            for i in range(1, N_GAMES + 1):
                score, steps, reason = run_rl_game(grid_type, agent)
                results[(grid_label, "RL")].append(score)
                w.writerow([grid_label, "RL", i, score, steps, reason])

    print(f"📄 CSV généré: {CSV_PATH}")

    # Moyennes
    mean_simple_astar = statistics.mean(results[("SIMPLE", "A*")])
    mean_simple_rl = statistics.mean(results[("SIMPLE", "RL")])
    mean_obs_astar = statistics.mean(results[("OBSTACLES", "A*")])
    mean_obs_rl = statistics.mean(results[("OBSTACLES", "RL")])

    print(f"SIMPLE    | A* avg={mean_simple_astar:.2f} | RL avg={mean_simple_rl:.2f}")
    print(f"OBSTACLES | A* avg={mean_obs_astar:.2f} | RL avg={mean_obs_rl:.2f}")

    # Graphe global (4 barres)
    labels = ["SIMPLE A*", "SIMPLE RL", "OBSTACLES A*", "OBSTACLES RL"]
    means = [mean_simple_astar, mean_simple_rl, mean_obs_astar, mean_obs_rl]

    fig = plt.figure()
    plt.bar(labels, means)
    plt.title(f"Comparaison scores moyens (n={N_GAMES} parties par algo/grille)")
    plt.ylabel("Score moyen")
    plt.grid(True, axis="y", alpha=0.25)
    fig.savefig(PLOT_PATH, dpi=160, bbox_inches="tight")
    plt.close(fig)

    print(f"✅ Graphe global: {PLOT_PATH}")


if __name__ == "__main__":
    main()
