from game.rl_environment import RLEnvironment
from game.settings import GridType
from ai.q_learning import QLearningAgent

def eval_model(episodes=50):
    env = RLEnvironment(grid_type=GridType.SIMPLE, max_steps=500)
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)  # exploitation
    agent.load("q_table_simple.pkl")

    scores = []
    for _ in range(episodes):
        state = env.reset()
        done = False
        while not done:
            action = agent.choose_action(state)
            out = env.step(action)
            state = out.next_state
            done = out.done
        scores.append(env.env.score)

    print("Episodes:", episodes)
    print("Average score:", sum(scores)/len(scores))
    print("Max score:", max(scores))
    print("Scores:", scores[:20], "..." if len(scores) > 20 else "")

if __name__ == "__main__":
    eval_model()
