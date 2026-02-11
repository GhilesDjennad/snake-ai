# train_rl.py
from collections import deque

from game.rl_environment import RLEnvironment
from game.settings import GridType
from ai.q_learning import QLearningAgent


def train():
    env = RLEnvironment(grid_type=GridType.SIMPLE, max_steps=800)
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0)

    max_episodes = 20000
    epsilon_decay = 0.995
    min_epsilon = 0.02

    window = 100
    scores = deque(maxlen=window)

    best_avg = float("-inf")
    patience = 3000
    no_improve = 0

    print("🐍 Training Q-Learning (PRO) | SIMPLE grid")
    print(f"Episodes max: {max_episodes} | window={window} | patience={patience}")

    for ep in range(1, max_episodes + 1):
        state = env.reset()
        done = False
        total_reward = 0.0

        while not done:
            action = agent.choose_action(state)
            out = env.step(action)
            agent.update(state, action, out.reward, out.next_state, out.done)

            state = out.next_state
            total_reward += out.reward
            done = out.done

        # epsilon decay
        if agent.epsilon > min_epsilon:
            agent.epsilon *= epsilon_decay

        scores.append(env.env.score)
        avg = sum(scores) / len(scores)

        # sauvegarde best model
        if len(scores) == window and avg > best_avg:
            best_avg = avg
            no_improve = 0
            agent.save("q_table_best.pkl")
            print(f"🏆 New best avg={best_avg:.2f} at ep {ep} | saved q_table_best.pkl")
        else:
            no_improve += 1

        # log régulier
        if ep % 200 == 0:
            print(f"Ep {ep:5d} | last_score={env.env.score:3d} | "
                  f"avg({len(scores):3d})={avg:6.2f} | eps={agent.epsilon:.3f} | "
                  f"Q_states={len(agent.q_table):3d} | no_improve={no_improve}")

        # early stop
        if len(scores) == window and no_improve >= patience:
            print(f"✅ Early stop at ep {ep} | best_avg={best_avg:.2f}")
            break

    agent.save("q_table_final.pkl")
    print("💾 Saved models/q_table_final.pkl")


if __name__ == "__main__":
    train()
