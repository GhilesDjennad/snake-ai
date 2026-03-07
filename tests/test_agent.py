"""
Script de test simple pour vérifier le bon fonctionnement de l'agent Q-Learning.

Objectif :
----------
Valider rapidement :
- l'initialisation de la Q-table
- la sélection d'action (epsilon-greedy)
- la mise à jour des Q-values (update)

Ce script est utile pour :
- debug
- comprendre le fonctionnement interne de l'agent
- tester sans lancer tout le jeu

Scénario :
----------
1) Créer un agent avec epsilon=0 (exploitation pure)
2) Accéder à un état (initialisation automatique dans la Q-table)
3) Choisir une action
4) Appliquer une mise à jour Q-learning
5) Observer l'évolution des Q-values

Utilisation :
-------------
python test_agent.py
"""

import os, sys

# ensure project root is on sys.path for imports
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root not in sys.path:
    sys.path.insert(0, root)

from ai.q_learning import QLearningAgent


# ==================================================
# 1) Création de l'agent
# ==================================================
# epsilon=0.0 → aucune exploration → toujours exploitation
agent = QLearningAgent(epsilon=0.0)

# État arbitraire (exemple)
s = 5

# ==================================================
# 2) Accès à la Q-table (initialisation implicite)
# ==================================================
print("Q(s) =", agent._q(s))
# attendu : [0.0, 0.0, 0.0]

# ==================================================
# 3) Choix d'action
# ==================================================
a = agent.choose_action(s)
print("action =", a)

# ==================================================
# 3.1 Tie-breaking randomness
# ==================================================
# si toutes les valeurs Q sont égales, la décision devrait être aléatoire
agent.q_table[s] = [1.0, 1.0, 1.0]
actions = {agent.choose_action(s) for _ in range(30)}
print("tie actions=" , actions)
assert actions == {0, 1, 2}, "choose_action should randomize among equal Q-values"

# Note :
# Comme toutes les valeurs sont égales (0),
# index(max) retourne 0 (première action).

# ==================================================
# 4) Mise à jour Q-learning
# ==================================================
agent.update(
    state=s,
    action=a,
    reward=1.0,
    next_state=6,
    done=False
)

# ==================================================
# 5) Vérification après update
# ==================================================
print("Q(s) après update =", agent._q(s))

# Attendu :
# La valeur Q(s,a) devrait augmenter (> 0)
