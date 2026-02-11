# ai/q_learning.py
import random
import pickle
import os


class QLearningAgent:
    """
    Q-Learning avec Q-table:
      Q[state] = [Q_gauche, Q_tout_droit, Q_droite]
    """

    def __init__(self, alpha=0.1, gamma=0.9, epsilon=1.0):
        self.alpha = alpha      # taux d'apprentissage
        self.gamma = gamma      # discount futur
        self.epsilon = epsilon  # exploration
        self.q_table = {}       # dict: state(int) -> [float,float,float]

    def _q(self, state: int):
        # initialise à 0 si l'état n'existe pas
        if state not in self.q_table:
            self.q_table[state] = [0.0, 0.0, 0.0]
        return self.q_table[state]

    def choose_action(self, state: int) -> int:
        """
        Epsilon-greedy:
        - avec proba epsilon: action aléatoire
        - sinon: meilleure action selon Q
        """
        if random.random() < self.epsilon:
            return random.randint(0, 2)

        q_values = self._q(state)
        best = max(q_values)
        return q_values.index(best)

    def update(self, state: int, action: int, reward: float, next_state: int, done: bool):
        """
        Mise à jour Q-learning:
          Q(s,a) <- Q(s,a) + alpha * (target - Q(s,a))
        où:
          target = reward                  si done
          target = reward + gamma*maxQ(s') sinon
        """
        q_values = self._q(state)
        old_q = q_values[action]

        if done:
            target = reward
        else:
            target = reward + self.gamma * max(self._q(next_state))

        q_values[action] = old_q + self.alpha * (target - old_q)

    # --------- Save / Load ---------
    def save(self, filename: str = "q_table.pkl"):
        os.makedirs("models", exist_ok=True)
        path = os.path.join("models", filename)
        with open(path, "wb") as f:
            pickle.dump(self.q_table, f)
        print(f"💾 Q-table sauvegardée: {path}")

    def load(self, filename: str = "q_table.pkl") -> bool:
        path = os.path.join("models", filename)
        if os.path.exists(path):
            with open(path, "rb") as f:
                self.q_table = pickle.load(f)
            print(f"📦 Q-table chargée: {path}")
            return True
        print(f"⚠️  Aucune Q-table trouvée: {path}")
        return False
