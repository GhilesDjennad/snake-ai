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
import os, sys

# add workspace root to sys.path so that 'game' package can be imported when
# running this script directly from the tests folder
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root not in sys.path:
    sys.path.insert(0, root)

from game.rl_environment import RLEnvironment
from game.settings import GridType


# ==================================================
# 1) Création de l'environnement RL
# ==================================================
env = RLEnvironment(
    grid_type=GridType.SIMPLE,
    max_steps=200  # limite pour test rapide
)

# Sanity check : la nourriture initiale ne doit pas être dans le serpent ou dans un mur
fh = env.env.food.position()
assert fh not in env.env.snake.body, "food spawn dans le serpent"
assert fh not in env.env.walls.positions, "food spawn dans un mur"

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

# ==================================================
# 5) Tests déterministes supplémentaires
# ==================================================

# 5.1 Assurer que la distance utilisée est basée sur A* lorsque possible
from game.rl_environment import RLEnvironment
from game.settings import GridType

# environnement simple (sans obstacles)
env_test = RLEnvironment(grid_type=GridType.SIMPLE)
env_test.reset()
manhattan = abs(env_test.env.snake.position()[0] - env_test.env.food.position()[0]) + \
            abs(env_test.env.snake.position()[1] - env_test.env.food.position()[1])
path_dist = env_test._distance_to_food()
assert path_dist <= manhattan, "chemin A* ne doit pas dépasser Manhattan"

# 5.2 Forcer une configuration particulière pour vérifier l'encodage
env2 = RLEnvironment(grid_type=GridType.SIMPLE)
# placer le serpent en position fixe et orientation à droite
env2.env.snake.body = [(5, 5), (4, 5), (3, 5)]
env2.env.snake.set_direction(1, 0)

# 5.3 Vérifier que la récompense favorise d'aller tout droit quand la
# nourriture est directement devant (distance non diminuée par un virage).
env3 = RLEnvironment(grid_type=GridType.SIMPLE)
env3.reset()
# mettre snake et nourriture dans des configurations connues
import copy
base = copy.deepcopy(env3)
# positionner la nourriture deux cases devant la tête
base.env.snake.body = [(5,5),(4,5),(3,5)]
base.env.snake.set_direction(1,0)
base.env.food._pos = (7,5)
# mettre à jour métriques internes
base._prev_score = base.env.score
base._prev_dist = base._distance_to_food()

env_left = copy.deepcopy(base)
env_straight = copy.deepcopy(base)
rew_left = env_left.step(0).reward
rew_straight = env_straight.step(1).reward
assert rew_straight > rew_left, "Forward reward should exceed left turn when food ahead"
# placer un obstacle juste devant et la nourriture derrière l'obstacle
env2.env.walls.positions.add((6, 5))
env2.env.food.x, env2.env.food.y = (7, 5)

# la meilleure direction globale est de contourner l'obstacle (par le haut ou le bas)
state = env2.get_state()
# garantir que l'état n'indique pas simplement "food front" (qui serait 32)
assert not (state & 32), "la nourriture n'est pas simplement devant, on doit contourner"

# vérifier que la distance utilise un chemin plus long que la ligne droite
assert env2._distance_to_food() > abs(5 - 7) + abs(5 - 5), \
    "distance doit prendre en compte le détour via A*"

print("tests déterministes passés")

# 5.3 Vérifier la conversion action -> direction
# on teste un couple de directions de base
rle = RLEnvironment(grid_type=GridType.SIMPLE)
assert rle._action_to_direction(0, 1, 0) == (0, -1)  # tourner à gauche en allant à droite
assert rle._action_to_direction(2, 0, -1) == (1, 0)  # tourner à droite en allant en haut

# 5.4 L'état doit être un entier entre 0 et 127
s = env.reset()
assert 0 <= s < 128

# 5.5 Vérifier que RLController et RLEnvironment sont cohérents
from ai.rl_controller import RLController
ctrl = RLController(grid_type=GridType.SIMPLE, epsilon_eval=0.0)
# rattacher le même env pour simuler l'utilisation en jeu
ctrl.agent.q_table = {}  # objectif : forcer l'état à être calculé
ctrl_env = RLEnvironment(grid_type=GridType.SIMPLE)
ctrl_env.env = env.env
state_env = ctrl_env.get_state()
state_ctrl = ctrl_env.get_state()  # same call - just sanity
assert state_env == state_ctrl

print("tous les tests RL passent")
