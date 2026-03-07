"""
Script d'entraînement d'un agent Q-Learning pour le jeu Snake.

Objectif :
----------
- Entraîner une Q-table (Q[state] = [Q_left, Q_forward, Q_right]) sur :
  - une grille SIMPLE
  - une grille MAZE / OBSTACLES
  - ou les deux

Le script :
-----------
1) crée l'environnement RL (RLEnvironment)
2) crée l'agent QLearningAgent (epsilon-greedy)
3) exécute une boucle d'entraînement sur N épisodes
4) log les métriques dans un CSV (dossier logs/)
5) sauvegarde la Q-table dans models/

Fichiers générés :
-----------------
- logs/rl_train_simple.csv
- logs/rl_train_maze.csv
- models/q_table_simple.pkl
- models/q_table_maze.pkl

Exemples d'utilisation :
-----------------------
    # Entraîner sur la grille simple
    python train_rl.py --grid simple --episodes 2000 --max_steps 5000

    # Entraîner sur la grille maze/obstacles
    python train_rl.py --grid maze --episodes 5000 --max_steps 7000

    # Entraîner sur les deux grilles
    python train_rl.py --grid both

Notes importantes :
------------------
- epsilon démarre à 1.0 (exploration forte) puis décroît progressivement.
- min_epsilon empêche l'exploration de devenir nulle trop tôt.
- max_steps limite la longueur d'un épisode (évite les boucles infinies).
"""

import os
import csv
import argparse

from game.rl_environment import RLEnvironment
from ai.q_learning import QLearningAgent
from game.settings import GridType

def train(grid_type: GridType, episodes: int = 2000, max_steps: int = 5000, debug: bool = False):
    """
    Entraîne un agent Q-learning sur un type de grille donné.

    Parameters
    ----------
    grid_type : GridType
        Type de grille (SIMPLE ou OBSTACLES).

    episodes : int
        Nombre d'épisodes d'entraînement.

    max_steps : int
        Nombre maximum d'actions par épisode.
        Utile pour :
        - éviter les épisodes interminables
        - rendre l'entraînement stable
    """
    grid_name = "simple" if grid_type == GridType.SIMPLE else "maze"

    print(f"Training Q-Learning ({grid_name.upper()} grid)")
    print(f"Episodes: {episodes} | max_steps: {max_steps}")

    # ==================================================
    # 1) Environment + Agent
    # ==================================================
    # L'environnement RL encapsule le jeu et expose reset()/step(action)
    env = RLEnvironment(grid_type=grid_type, max_steps=max_steps, debug=debug)

    # L'agent apprend une Q-table via Q-learning
    agent = QLearningAgent(
        alpha=0.1,   # learning rate
        gamma=0.9,   # discount factor
        epsilon=1.0  # exploration (démarre à 100% random)
    )

    # Paramètres de décroissance d'epsilon (exploration -> exploitation)
    epsilon_decay = 0.995
    min_epsilon = 0.05

    # ==================================================
    # 2) Logging CSV
    # ==================================================
    os.makedirs("logs", exist_ok=True)
    csv_path = f"logs/rl_train_{grid_name}.csv"

    with open(csv_path, mode="w", newline="") as csv_file:
        writer = csv.writer(csv_file)

        # En-tête du CSV : une ligne par épisode
        writer.writerow([
            "episode",
            "score",
            "total_reward",
            "steps",
            "epsilon",
            "avg_score_100",
            "q_states"
        ])

        print(f"Logging -> {csv_path}")

        # Rolling average pour visualiser la progression (moyenne glissante)
        scores_window = []
        window_size = 100

        # ==================================================
        # 3) Training Loop
        # ==================================================
        for ep in range(1, episodes + 1):
            # reset() renvoie l'état initial
            state = env.reset()
            done = False

            total_reward = 0.0
            steps = 0

            # Boucle de l'épisode (jusqu'à collision, ou max_steps)
            while not done:
                # 1) Choix action avec epsilon-greedy
                action = agent.choose_action(state)

                # 2) Appliquer l'action dans l'environnement
                out = env.step(action)

                # 3) Mise à jour Q-learning
                agent.update(
                    state=state,
                    action=action,
                    reward=out.reward,
                    next_state=out.next_state,
                    done=out.done
                )

                # 4) Avancer
                state = out.next_state
                total_reward += out.reward
                steps += 1
                done = out.done

            # Score final stocké dans le jeu (env.env = "vrai" environnement Snake)
            score = env.env.score

            # --- Rolling average (sur les 100 derniers épisodes) ---
            scores_window.append(score)
            if len(scores_window) > window_size:
                scores_window.pop(0)

            avg_score = sum(scores_window) / len(scores_window)

            # --- Écriture CSV ---
            writer.writerow([
                ep,
                score,
                round(total_reward, 3),
                steps,
                round(agent.epsilon, 5),
                round(avg_score, 3),
                len(agent.q_table)  # nombre d'états visités / appris
            ])
            csv_file.flush()

            # --- Epsilon decay ---
            # On réduit progressivement l'exploration pour exploiter davantage
            if agent.epsilon > min_epsilon:
                agent.epsilon *= epsilon_decay

            # --- Affichage console (tous les 100 épisodes) ---
            if ep % 100 == 0:
                print(
                    f"Ep {ep:4d} | "
                    f"score={score:2d} | "
                    f"total_reward={total_reward:7.2f} | "
                    f"epsilon={agent.epsilon:.3f} | "
                    f"avg100={avg_score:5.2f} | "
                    f"Q_states={len(agent.q_table)}"
                )

    # ==================================================
    # 4) Sauvegarde du modèle
    # ==================================================
    os.makedirs("models", exist_ok=True)
    model_name = f"q_table_{grid_name}.pkl"
    agent.save(model_name)

    print(f"Model saved -> models/{model_name}")
    print("Training finished")


def parse_args():
    """
    Parse les arguments de ligne de commande.

    Returns
    -------
    argparse.Namespace
        args.grid       : simple | maze | both
        args.episodes   : nombre d'épisodes
        args.max_steps  : steps max par épisode
    """
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--grid",
        choices=["simple", "maze", "both"],
        default="simple",
        help="Which grid to train on"
    )
    parser.add_argument("--episodes", type=int, default=2000)
    parser.add_argument("--max_steps", type=int, default=5000)
    parser.add_argument("--debug", action="store_true", help="Afficher des logs de debug dans l'environnement RL")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if args.grid == "simple":
        train(GridType.SIMPLE, episodes=args.episodes, max_steps=args.max_steps, debug=args.debug)
    elif args.grid == "maze":
        train(GridType.OBSTACLES, episodes=args.episodes, max_steps=args.max_steps, debug=args.debug)
    else:
        # both
        train(GridType.SIMPLE, episodes=args.episodes, max_steps=args.max_steps, debug=args.debug)
        train(GridType.OBSTACLES, episodes=args.episodes, max_steps=args.max_steps, debug=args.debug)
