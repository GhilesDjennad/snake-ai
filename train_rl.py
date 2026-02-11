# train_rl.py
from game.rl_environment import RLEnvironment
from game.settings import GridType
from ai.q_learning import QLearningAgent


def train():
    env = RLEnvironment(grid_type=GridType.SIMPLE, max_steps=500)
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0)

    episodes = 2000
    epsilon_decay = 0.995
    min_epsilon = 0.05

    print("🐍 Training Q-Learning (SIMPLE grid)")
    print(f"Episodes: {episodes}")

    for ep in range(1, episodes + 1):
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

        # log simple
        if ep % 100 == 0:
            print(f"Ep {ep:4d} | score={env.env.score:2d} | "
                  f"total_reward={total_reward:7.2f} | epsilon={agent.epsilon:.3f} | "
                  f"Q_states={len(agent.q_table)}")

    agent.save("q_table_simple.pkl")
    print("✅ Done. Saved models/q_table_simple.pkl")


if __name__ == "__main__":
    train()
