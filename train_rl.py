import os
import csv

from game.rl_environment import RLEnvironment
from ai.q_learning import QLearningAgent
from game.settings import GridType


def train():
    print("🐍 Training Q-Learning (SIMPLE grid)")

    # --------------------------------------------------
    # Environment + agent
    # --------------------------------------------------
    env = RLEnvironment(grid_type=GridType.SIMPLE, max_steps=5000)

    agent = QLearningAgent(
        alpha=0.1,
        gamma=0.9,
        epsilon=1.0
    )

    episodes = 2000
    epsilon_decay = 0.995
    min_epsilon = 0.05

    # --------------------------------------------------
    # Logging CSV
    # --------------------------------------------------
    os.makedirs("logs", exist_ok=True)
    csv_path = "logs/rl_train.csv"

    csv_file = open(csv_path, mode="w", newline="")
    writer = csv.writer(csv_file)

    writer.writerow([
        "episode",
        "score",
        "total_reward",
        "steps",
        "epsilon",
        "avg_score_100",
        "q_states"
    ])

    print(f"📄 Logging -> {csv_path}")

    # --------------------------------------------------
    # Rolling average stats
    # --------------------------------------------------
    scores_window = []
    window_size = 100

    # --------------------------------------------------
    # Training loop
    # --------------------------------------------------
    for ep in range(1, episodes + 1):

        state = env.reset()
        done = False

        total_reward = 0.0
        steps = 0

        while not done:
            action = agent.choose_action(state)

            # IMPORTANT : env.step retourne StepOutput
            out = env.step(action)

            agent.update(
                state,
                action,
                out.reward,
                out.next_state,
                out.done
            )

            state = out.next_state
            total_reward += out.reward
            steps += 1
            done = out.done

        score = env.env.score

        # --------------------------------------------------
        # Rolling average
        # --------------------------------------------------
        scores_window.append(score)
        if len(scores_window) > window_size:
            scores_window.pop(0)

        avg_score = sum(scores_window) / len(scores_window)

        # --------------------------------------------------
        # CSV write
        # --------------------------------------------------
        writer.writerow([
            ep,
            score,
            round(total_reward, 3),
            steps,
            round(agent.epsilon, 5),
            round(avg_score, 3),
            len(agent.q_table)
        ])

        csv_file.flush()

        # --------------------------------------------------
        # Epsilon decay
        # --------------------------------------------------
        if agent.epsilon > min_epsilon:
            agent.epsilon *= epsilon_decay

        # --------------------------------------------------
        # Console display
        # --------------------------------------------------
        if ep % 100 == 0:
            print(
                f"Ep {ep:4d} | "
                f"score={score:2d} | "
                f"total_reward={total_reward:7.2f} | "
                f"epsilon={agent.epsilon:.3f} | "
                f"avg100={avg_score:5.2f} | "
                f"Q_states={len(agent.q_table)}"
            )

    csv_file.close()

    # --------------------------------------------------
    # Save model
    # --------------------------------------------------
    os.makedirs("models", exist_ok=True)
    agent.save("q_table_simple.pkl")

    print("💾 Model saved -> models/q_table_simple.pkl")
    print("✅ Training finished")


if __name__ == "__main__":
    train()
