from ai.q_learning import QLearningAgent

def action_to_dir(action_idx: int, dx: int, dy: int):
    """0=gauche, 1=tout droit, 2=droite -> (dx,dy) absolu"""
    if action_idx == 0:
        return (dy, -dx)
    if action_idx == 1:
        return (dx, dy)
    return (-dy, dx)

class RLController:
    def __init__(self, model_name="q_table_best.pkl"):
        self.agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)  # exploitation
        loaded = self.agent.load(model_name)
        if not loaded:
            raise FileNotFoundError(f"models/{model_name} introuvable")

    def next_move(self, rl_env):
        state = rl_env.get_state()
        action_idx = self.agent.choose_action(state)

        dx, dy = rl_env.env.snake.get_direction()
        return action_to_dir(action_idx, dx, dy)
