# Snake AI

**Snake AI** est le jeu Snake écrit en Python avec Pygame. Il se joue au clavier ou se laisse piloter par deux intelligences artificielles : un algorithme de recherche de chemin **A\*** et un agent d'**apprentissage par renforcement** (Q-Learning). Dans le jeu, le projet s'appelle **SnA\*KLR**.

Le but est pédagogique : voir ces deux approches jouer en direct, puis les comparer avec des mesures.

![Partie en mode A* sur la grille vide : le chemin calculé vers la nourriture est tracé en jaune](docs/images/jeu-astar.png)

---

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Résultats](#résultats)
- [Prérequis et installation](#prérequis-et-installation)
- [Lancer le jeu](#lancer-le-jeu)
- [Modes de jeu](#modes-de-jeu)
- [Entraîner un agent RL](#entraîner-un-agent-rl)
- [Évaluer et comparer](#évaluer-et-comparer)
- [Tests](#tests)
- [Structure du projet](#structure-du-projet)
- [Base de données](#base-de-données)

---

## Fonctionnalités

- 🎮 **Jeu Snake** jouable au clavier, sur une grille de 25 × 25 cases.
- 🗺️ **Deux grilles** :
  - **vide** (`SIMPLE`) : des murs uniquement en bordure ;
  - **labyrinthe** (`OBSTACLES`) : environ 20 % de murs internes, tirés au hasard à chaque partie.
- 🤖 **Mode A\*** : le chemin le plus court vers la nourriture est recalculé à chaque pas et affiché sur la grille.
- 🧠 **Mode Q-Learning** : un agent entraîné, avec une Q-table par grille.
- 💾 **Statistiques** de chaque partie enregistrées dans une base SQLite et consultables dans l'écran *Statistics*.
- 📈 **Scripts** d'entraînement, de graphes et d'évaluation.
- 🔊 **Effets sonores** et mode plein écran.

---

## Résultats

Sur 500 parties par algorithme et par grille, obtenues avec `python evaluate.py` :

| Grille | Algorithme | Score moyen | Marge (95 %) | Médiane | Maximum |
|---|---|---|---|---|---|
| Vide | A* | 78,3 | ± 2,0 | 78 | 148 |
| Vide | RL | 79,6 | ± 1,8 | 81 | 131 |
| Vide | Aléatoire | 0,1 | ± 0,0 | 0 | 2 |
| Labyrinthe | A* | 11,4 | ± 0,9 | 9 | 65 |
| Labyrinthe | RL | 11,4 | ± 0,9 | 8 | 59 |
| Labyrinthe | Aléatoire | 0,0 | ± 0,0 | 0 | 1 |

Le score compte la nourriture mangée pendant une partie.

![Score moyen sur 500 parties : A* et Q-Learning font jeu égal sur les deux grilles, le hasard ne mange presque rien](docs/images/score-sur-500-parties.png)

- **L'agent RL fait jeu égal avec A\*** : l'écart entre les deux reste dans la marge d'erreur.
- **C'est logique, vu la conception de l'agent** : dans son état, la direction de la nourriture est celle du prochain pas du chemin A\*. L'agent a appris à suivre ce guide, tout en évitant les obstacles immédiats grâce à ses trois indicateurs de danger.
- **L'agent a bien appris quelque chose** : un joueur qui tourne au hasard ne mange presque rien.
- **Les fins de partie diffèrent** : A\* s'arrête dès qu'il ne trouve plus de chemin vers la nourriture, alors que l'agent RL continue jusqu'à la collision.
- **Le labyrinthe est difficile pour tous** : ses murs, tirés au hasard, créent souvent des impasses.

---

## Prérequis et installation

**Python 3.10, 3.11 ou 3.12** : Matplotlib 3.10 demande au moins Python 3.10, et la version de NumPy figée dans `requirements.txt` (1.26.4) n'existe pas en version précompilée pour Python 3.13.

```bash
pip install -r requirements.txt
```

Les dépendances sont `pygame`, `numpy` et `matplotlib`.

---

## Lancer le jeu

```bash
python main.py
```

Une fenêtre Pygame s'ouvre sur l'écran d'accueil. Dans le menu, naviguez avec `↑` / `↓` et validez avec `Entrée` :

- **Play** lance une partie ;
- **Settings** change de grille (vide ou labyrinthe) ;
- **Statistics** affiche les statistiques des parties enregistrées ;
- **Exit** quitte le jeu.

### Contrôles en jeu

| Touche | Action |
|--------|--------|
| `↑` `↓` `←` `→` | Déplacement manuel |
| `A` | Activer ou désactiver le mode A\* |
| `R` | Activer ou désactiver le mode RL |
| `N` | Nouvelle partie |
| `Échap` | Revenir au menu et enregistrer la partie |
| `F` | Plein écran |

> **Note :** les modes A\* et RL s'excluent : activer l'un désactive l'autre. Le panneau de droite indique le mode et la grille en cours ; tout se pilote au clavier.

---

## Modes de jeu

### Mode A\*

À chaque pas, A\* cherche le chemin le plus court entre la tête du serpent et la nourriture, avec la distance de Manhattan comme heuristique. Sont interdits : les murs, le corps du serpent (sauf la queue, qui va se libérer) et la case juste derrière la tête, pour éviter un demi-tour.

La nourriture est placée en priorité à un endroit qu'A\* peut atteindre : jusqu'à 100 essais au hasard, puis n'importe quelle case libre. Si A\* ne trouve plus de chemin, la partie s'arrête.

### Mode Q-Learning

- **Actions** : trois actions relatives à la direction du serpent : tourner à gauche, aller tout droit, tourner à droite.
- **État** : 7 bits, soit 128 états possibles :
  - un danger devant, à gauche ou à droite (mur ou corps) ;
  - la direction de la nourriture : devant, derrière, à gauche ou à droite.

  Cette direction est celle du **prochain pas du chemin A\*** quand il existe, et celle de la nourriture sinon.
- **Récompenses** : +10 quand le serpent mange, −10 en cas de collision, −0,03 à chaque pas, +0,2 s'il se rapproche de la nourriture et −0,1 s'il s'en éloigne, plus des pénalités contre les boucles.
- **Apprentissage** : α = 0,1 et γ = 0,9. L'exploration ε part de 1 et diminue jusqu'à 0,05 (× 0,995 à chaque épisode).

En jeu, l'agent n'explore plus : il choisit toujours la meilleure action de sa Q-table. Les Q-tables sont rechargées automatiquement depuis `models/`.

---

## Entraîner un agent RL

```bash
python train_rl.py --grid simple --episodes 2000 --max_steps 5000
```

| Option | Valeurs | Description |
|--------|---------|-------------|
| `--grid` | `simple`, `maze`, `both` | Grille d'entraînement (`maze` correspond au labyrinthe) |
| `--episodes` | entier | Nombre d'épisodes (2 000 par défaut) |
| `--max_steps` | entier | Nombre maximal de pas par épisode (5 000 par défaut) |
| `--debug` | — | Affiche le détail des états, des actions et des récompenses |

Un épisode s'arrête aussi après 250 pas sans manger, avec une pénalité.

Fichiers produits :

- **`logs/rl_train_<grid>.csv`** : score, récompense totale, nombre de pas, ε, score moyen sur 100 épisodes et nombre d'états appris ;
- **`models/q_table_<grid>.pkl`** : la Q-table, rechargée automatiquement en jeu.

Les Q-tables fournies ont été entraînées sur 2 000 épisodes par grille.

![Score moyen sur les 100 derniers épisodes pendant l'entraînement, sur la grille vide et sur le labyrinthe](docs/images/apprentissage.png)

---

## Évaluer et comparer

| Commande | Résultat |
|----------|----------|
| `python evaluate.py` | Fait jouer A\*, l'agent RL et un joueur aléatoire sur 500 parties par grille, sans affichage, et affiche le tableau des [résultats](#résultats). Option : `--games` pour changer le nombre de parties. |
| `python plot_training.py` | Trace les courbes d'entraînement dans `plots/` à partir des fichiers CSV de `logs/`. |
| `python compare_data.py` | Trace des graphes de comparaison dans `compare_graphes/` à partir des parties enregistrées dans la base SQLite. |

Les parties de `evaluate.py` sont reproductibles : chacune utilise sa propre graine aléatoire. Le script n'écrit rien dans la base de données.

---

## Tests

Les fichiers du dossier `tests/` sont des scripts de vérification, à lancer avec Python :

```bash
python tests/test_agent.py    # Q-table, choix d'action et mise à jour
python tests/test_rl_env.py   # environnement RL et chargement des Q-tables
python tests/test_db.py       # enregistrement d'une partie dans la base
```

> ⚠️ `tests/test_db.py` supprime `database/saves.db` avant de s'exécuter : toutes les statistiques enregistrées sont alors perdues.

---

## Structure du projet

```
snake-ai/
├── ai/                       # Intelligence artificielle
│   ├── astar.py              #   Algorithme A*
│   ├── q_learning.py         #   Agent Q-Learning (Q-table)
│   └── rl_controller.py      #   Pilotage du serpent par l'agent en jeu
│
├── game/                     # Logique du jeu
│   ├── environment.py        #   Partie : serpent, nourriture, score, mode A*
│   ├── rl_environment.py     #   Environnement RL : états, actions, récompenses
│   ├── snake.py              #   Serpent
│   ├── food.py               #   Nourriture, placée là où A* peut l'atteindre
│   ├── walls.py              #   Murs
│   ├── settings.py           #   Dimensions, couleurs, types de grille
│   └── grid/                 #   Grille vide et labyrinthe
│
├── ui/                       # Interface Pygame
│   ├── screen_manager.py     #   Navigation entre les écrans
│   ├── splash_screen.py      #   Écran d'accueil
│   ├── menu_screen.py        #   Menu
│   ├── game_screen.py        #   Écran de jeu
│   ├── stats_screen.py       #   Statistiques
│   ├── components.py         #   Boutons, textes, couleurs
│   ├── display_manager.py    #   Fenêtre et plein écran
│   └── sound_manager.py      #   Effets sonores
│
├── database/                 # Persistance
│   ├── stats_db.py           #   Accès à la base SQLite
│   └── saves.db              #   Base des parties jouées (créée à la première partie)
│
├── assets/sounds/            # Effets sonores
├── logs/                     # CSV d'entraînement
├── models/                   # Q-tables entraînées
├── plots/                    # Courbes d'entraînement
├── compare_graphes/          # Graphes tirés de la base
├── tests/                    # Scripts de vérification
├── docs/images/              # Images du README
│
├── main.py                   # Point d'entrée du jeu
├── train_rl.py               # Entraînement de l'agent
├── evaluate.py               # Évaluation sur de nombreuses parties
├── plot_training.py          # Courbes d'entraînement
├── compare_data.py           # Graphes à partir de la base
├── requirements.txt          # Dépendances Python
└── README.md
```

---

## Base de données

Chaque partie jouée dans l'interface est enregistrée dans `database/saves.db`, dans la table `games` : grille, algorithme, score, nombre de pas, durée, dates de début et de fin. La base est créée automatiquement à la première partie.

Le module `database/stats_db.py` expose notamment :

| Fonction | Description |
|----------|-------------|
| `start_game(grid_type, algo)` | Ouvre l'enregistrement d'une partie |
| `end_game(session, final_score, steps)` | Termine et sauvegarde la partie |
| `top_scores(limit)` | Meilleurs scores |
| `avg_by_algo()` | Moyennes par algorithme |
| `get_stats_summary()` | Résumé utilisé par l'écran *Statistics* |
| `get_recent_games(limit)` | Dernières parties jouées |

---

## Auteur

**Ghiles Djennad**
