"""
Implémentation d'un agent Q-Learning basé sur une Q-table.

Principe du Q-Learning :
-----------------------
Le Q-Learning est un algorithme de Reinforcement Learning (RL) qui apprend
une politique optimale en estimant la valeur des actions dans chaque état.

On apprend une fonction :
    Q(state, action)

qui représente la "qualité" d'une action dans un état donné.

Dans ce projet :
-----------------------
- Un état est encodé sous forme d'un entier (state: int).
- Les actions possibles sont :
    0 → tourner à gauche
    1 → aller tout droit
    2 → tourner à droite

Donc :
    Q[state] = [Q_gauche, Q_tout_droit, Q_droite]

Structure :
-----------
- q_table : dictionnaire {state: [q1, q2, q3]}
- Politique : epsilon-greedy (exploration vs exploitation)
- Sauvegarde : pickle (.pkl)

Utilisation typique :
--------------------
agent = QLearningAgent()

action = agent.choose_action(state)
agent.update(state, action, reward, next_state, done)

agent.save("q_table.pkl")
agent.load("q_table.pkl")
"""

import random
import pickle
import os
from typing import Dict, List


class QLearningAgent:
    """
    Agent de Q-Learning utilisant une Q-table.

    Parameters
    ----------
    alpha : float
        Taux d'apprentissage (learning rate).
        → contrôle la vitesse d'apprentissage (0.1 typique)

    gamma : float
        Facteur de discount (importance des récompenses futures).
        → proche de 1 = vision long terme

    epsilon : float
        Taux d'exploration (epsilon-greedy).
        → 1.0 = full exploration, 0 = exploitation pure

    Attributes
    ----------
    q_table : dict[int, list[float]]
        Table Q :
        clé = état
        valeur = liste de 3 Q-values (gauche, tout droit, droite)
    """

    def __init__(self, alpha: float = 0.1, gamma: float = 0.9, epsilon: float = 1.0):
        self.alpha = alpha      # taux d'apprentissage
        self.gamma = gamma      # importance du futur
        self.epsilon = epsilon  # exploration
        self.q_table: Dict[int, List[float]] = {}

    def _q(self, state: int) -> List[float]:
        """
        Retourne les Q-values pour un état donné.

        Si l'état n'existe pas encore dans la Q-table,
        il est initialisé avec des valeurs à 0.

        Parameters
        ----------
        state : int
            Représentation de l'état

        Returns
        -------
        list[float]
            Liste de 3 valeurs Q correspondant aux 3 actions
        """
        if state not in self.q_table:
            self.q_table[state] = [0.0, 0.0, 0.0]
        return self.q_table[state]

    def choose_action(self, state: int) -> int:
        """
        Choisit une action selon la stratégie epsilon-greedy.

        Principe :
        ----------
        - Avec probabilité epsilon → exploration (action aléatoire)
        - Sinon → exploitation (meilleure action selon Q)

        Parameters
        ----------
        state : int
            État courant

        Returns
        -------
        int
            Action choisie :
            0 = gauche, 1 = tout droit, 2 = droite
        """
        # Exploration
        if random.random() < self.epsilon:
            return random.randint(0, 2)

        # Exploitation : choisir aléatoirement parmi les meilleures actions
        q_values = self._q(state)
        best = max(q_values)
        best_actions = [i for i, v in enumerate(q_values) if v == best]
        # si plusieurs actions à égalité, on tire au hasard pour éviter les biais
        return random.choice(best_actions)

    def update(self, state: int, action: int, reward: float, next_state: int, done: bool):
        """
        Met à jour la Q-table selon la formule du Q-Learning.

        Formule :
        ---------
        Q(s,a) ← Q(s,a) + α * (target - Q(s,a))

        avec :
        - target = reward                        si état terminal (done)
        - target = reward + γ * max(Q(s'))       sinon

        Parameters
        ----------
        state : int
            État actuel (s)

        action : int
            Action prise (a)

        reward : float
            Récompense obtenue

        next_state : int
            État suivant (s')

        done : bool
            Indique si l'épisode est terminé
        """
        q_values = self._q(state)
        old_q = q_values[action]

        # Calcul de la cible (target)
        if done:
            target = reward
        else:
            target = reward + self.gamma * max(self._q(next_state))

        # Mise à jour Q-learning
        q_values[action] = old_q + self.alpha * (target - old_q)

    # ===============================
    # Sauvegarde / Chargement
    # ===============================

    def save(self, filename: str = "q_table.pkl"):
        """
        Sauvegarde la Q-table dans un fichier.

        Parameters
        ----------
        filename : str
            Nom du fichier (stocké dans le dossier "models/")
        """
        os.makedirs("models", exist_ok=True)
        path = os.path.join("models", filename)

        with open(path, "wb") as f:
            pickle.dump(self.q_table, f)

        print(f"Q-table sauvegardée: {path}")

    def load(self, filename: str = "q_table.pkl") -> bool:
        """
        Charge une Q-table depuis un fichier.

        Parameters
        ----------
        filename : str
            Nom du fichier dans "models/"

        Returns
        -------
        bool
            True si succès, False sinon
        """
        path = os.path.join("models", filename)

        if os.path.exists(path):
            with open(path, "rb") as f:
                self.q_table = pickle.load(f)

            print(f"Q-table chargée: {path}")
            return True

        print(f"Aucune Q-table trouvée: {path}")
        return False
