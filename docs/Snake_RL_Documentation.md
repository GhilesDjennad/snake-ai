# 🧠 Reinforcement Learning -- Snake AI

------------------------------------------------------------------------

## 🧠 1. C'est quoi le RL (cas du Snake)

Avec le **Q-Learning**, ton serpent :

-   Observe son environnement (vision locale)
-   Choisit une action
-   Agit
-   Reçoit une récompense
-   Met à jour sa mémoire (Q-table)

Contrairement à A\*, il ne connaît pas le chemin global. Il apprend par
essais / erreurs sur des milliers de parties.

------------------------------------------------------------------------

## 🔁 2. La boucle fondamentale du RL (épisode)

Chaque partie = 1 épisode

Reset() Tant que pas terminé : Observer état S Choisir action A Exécuter
A Observer récompense R Observer nouvel état S' Mettre à jour Q(S, A)

Dans le Snake : - Début d'épisode → serpent initialisé - Fin d'épisode →
collision ou max_steps atteint

------------------------------------------------------------------------

## 🌍 3. Architecture mise en place

Séparation claire :

-   Environment → moteur du jeu (manuel + A\*)
-   RLEnvironment → wrapper RL (reset / step)
-   QLearningAgent → cerveau
-   train_rl.py → entraînement
-   eval_rl.py → évaluation
-   main.py → intégration RL + A\* exclusifs

------------------------------------------------------------------------

## 🧩 4. L'état (State) -- Vision locale (128 états)

Au lieu d'utiliser la position globale (x, y), on encode uniquement ce
que la tête du serpent perçoit localement.

### 🔴 3 bits -- Danger relatif

-   Danger devant
-   Danger à gauche
-   Danger à droite

Danger = mur OU corps.

### 🍎 4 bits -- Position relative de la nourriture

Encodée relativement à la direction actuelle du serpent :

-   food_front
-   food_back
-   food_left
-   food_right

Encodage final (7 bits → 128 états) :

danger_front \* 1 danger_left \* 2 danger_right \* 4 food_left \* 8
food_right \* 16 food_front \* 32 food_back \* 64

------------------------------------------------------------------------

## 🎮 5. Les actions

Actions relatives :

-   0 → Tourner à gauche
-   1 → Continuer tout droit
-   2 → Tourner à droite

------------------------------------------------------------------------

## 🎁 6. La récompense (Reward Function)

Reward shaping utilisé :

-   +10 → Manger
-   -10 → Collision
-   -0.01 → Pénalité temps
-   +0.2 → Se rapprocher
-   -0.2 → S'éloigner

------------------------------------------------------------------------

## 📈 7. La Q-Table

Q\[state\] = \[Q_left, Q_straight, Q_right\]

Taille maximale théorique : 128 états En pratique : \~64 états visités

------------------------------------------------------------------------

## 🧮 8. Mise à jour Q-Learning

Q(s,a) ← Q(s,a) + α \[ r + γ max Q(s',a') − Q(s,a) \]

Paramètres : - α = 0.1 - γ = 0.9 - ε = exploration (epsilon-greedy)

------------------------------------------------------------------------

## 🎯 9. Exploration vs Exploitation

Stratégie ε-greedy : - ε élevé au début → exploration - ε diminue
progressivement - ε minimal ≈ 0.01

------------------------------------------------------------------------

## 🚀 10. Entraînement (Version PRO)

-   Mode headless (sans Pygame)
-   Moyenne glissante sur 100 épisodes
-   Sauvegarde automatique du meilleur modèle (q_table_best.pkl)
-   Early stopping si stagnation

------------------------------------------------------------------------

## 📊 11. Résultats

En SIMPLE grid :

-   Score moyen ≈ 24--25
-   Max ≈ 32
-   Politique stable

A\* reste plus performant car vision globale complète.

------------------------------------------------------------------------

## 🎮 12. Intégration dans le jeu

Modes exclusifs :

-   A → Toggle A\*
-   R → Toggle RL
-   Désactivation → retour manuel

Jamais A\* et RL en même temps.

------------------------------------------------------------------------

## 📂 13. Organisation du projet

ai/ q_learning.py rl_controller.py

game/ environment.py rl_environment.py render.py

models/ q_table_best.pkl q_table_final.pkl

train_rl.py eval_rl.py main.py

------------------------------------------------------------------------

## 🧠 Conclusion

Implémentation complète : - Vision locale 128 états - Actions
relatives - Reward shaping - Q-learning stable - Entraînement avancé -
Intégration temps réel
