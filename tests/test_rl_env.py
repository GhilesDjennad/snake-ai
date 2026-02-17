"""
Script de test pour l'environnement Reinforcement Learning (RLEnvironment).

Objectif :
----------
Valider le bon fonctionnement de :
- reset() → initialisation de l'état
- step(action) → transition (state, reward, done)
- logique de fin d'épisode (collision, max_steps, stagnation)

Ce script simule un agent aléatoire pour tester :
- la cohérence des états (0..127)
- les récompenses
- la terminaison des épisodes

Important :
-----------
- Ici on n'utilise PAS le Q-learning → actions aléatoires
- Permet de vérifier que l'environnement est stable avant entraînement

Utilisation :
-------------
python test_rl_env.py
"""

import random

from game.rl_environment import RLEnvironment
from game.settings import GridType


# ==================================================
# 1) Création de l'environnement RL
# ==================================================
env = RLEnvironment(
    grid_type=GridType.SIMPLE,
    max_steps=200  # limite pour test rapide
)

# ==================================================
# 2) Reset
# ==================================================
s = env.reset()
print("state0 =", s)

# Vérification :
# state doit être un entier entre 0 et 127

# ==================================================
# 3) Boucle d'épisode (agent aléatoire)
# ==================================================
done = False
total_reward = 0.0
steps = 0

while not done:
    # Action aléatoire (0 = gauche, 1 = tout droit, 2 = droite)
    a = random.randint(0, 2)

    # Appliquer l'action
    out = env.step(a)

    # Accumuler reward
    total_reward += out.reward
    steps += 1

    # Condition d'arrêt
    done = out.done

# ==================================================
# 4) Résultats
# ==================================================
print("done")
print("score =", env.env.score)
print("total_reward =", total_reward)
print("steps =", steps)

# Interprétation :
# - score : nombre de nourriture mangée
# - total_reward : somme des rewards (utile pour debug)
# - steps : durée de l'épisode

# Causes possibles de fin :
# - collision (env.env.done)
# - max_steps atteint
# - stagnation_limit atteint (anti-loop)
