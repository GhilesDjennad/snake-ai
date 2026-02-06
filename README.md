Le projet consiste en un jeu Snake implémenté avec plusieurs modes et configurations. Le jeu propose un mode manuel, où le joueur contrôle directement le serpent, et un mode automatique basé sur l’algorithme A*, permettant au serpent de se déplacer intelligemment vers la nourriture. Deux types de grilles sont disponibles : une grille classique avec des murs uniquement sur les bords, et une grille labyrinthique contenant des obstacles internes.

Une extension du projet introduit un mode automatique par apprentissage par renforcement (Reinforcement Learning) utilisant le Q-Learning à vision locale. Afin d’éviter un espace d’états trop grand lié à la taille de la grille, l’agent ne stocke pas la position globale du serpent, mais uniquement les informations locales autour de la tête (128 états). Cette approche permet un apprentissage efficace et généralisable, quel que soit la taille ou le type de grille, en se basant sur les dangers, la direction de la nourriture et les mouvements possibles.


1 snake-ai/
    2 ├── ai/
    3 │   ├── astar.py
    4 │   └── __init__.py
    5 ├── docs/
    6 │   └── RL.md
    7 ├── game/
    8 │   ├── environment.py
    9 │   ├── food.py
   10 │   ├── render.py
   11 │   ├── settings.py
   12 │   ├── snake.py
   13 │   ├── walls.py
   14 │   ├── __init__.py
   15 │   └── grid/
   16 │       ├── grid.py
   17 │       ├── maze_grid.py
   18 │       ├── simple_grid.py
   19 │       └── __init__.py
   20 ├── main.py
   21 └── README.md