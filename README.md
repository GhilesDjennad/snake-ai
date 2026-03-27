# Snake AI

**Snake AI** est un projet Python mettant en œuvre le jeu classique Snake enrichi de deux modes d'intelligence artificielle : un algorithme de recherche de chemin **A\*** et un agent d'**apprentissage par renforcement** (Q-Learning). Le projet a vocation pédagogique : expérimenter des algorithmes d'IA dans un environnement ludique et visuel.

---

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Prérequis & Installation](#prérequis--installation)
- [Lancer le jeu](#lancer-le-jeu)
- [Modes de jeu](#modes-de-jeu)
- [Entraîner un agent RL](#entraîner-un-agent-rl)
- [Visualiser l'entraînement](#visualiser-lentraînement)
- [Tests](#tests)
- [Structure du projet](#structure-du-projet)
- [Base de données](#base-de-données)

---

## Fonctionnalités

- 🎮 **Jeu Snake classique** jouable au clavier.
- 🗺️ **Deux types de grilles** :
  - `SIMPLE` : murs uniquement en bordure.
  - `OBSTACLES` : murs internes générés aléatoirement.
- 🤖 **Mode A\*** : chemin optimal calculé dynamiquement vers la nourriture.
- 🧠 **Mode RL (Q-Learning)** : agent entraîné sur 128 états locaux, capable d'apprendre une politique de navigation.
- 💾 **Sauvegarde automatique** des statistiques de parties dans une base SQLite.
- 📈 **Scripts d'entraînement et de visualisation** des courbes de progression.
- 🔊 **Effets sonores** (clics, manger, fin de partie) chargés depuis `assets/sounds/`.
- ✅ **Tests unitaires** pour l'agent et l'environnement RL.

---

## Prérequis & Installation

**Python 3.8+** requis. Installez les dépendances avec :

```bash
pip install -r requirements.txt
```

Les dépendances principales incluent `pygame`, `numpy` et `matplotlib`.

---

## Lancer le jeu

```bash
python main.py
```

Une fenêtre Pygame s'ouvre. Naviguez dans le menu avec les flèches `↑` / `↓` et validez avec `Entrée`.

### Contrôles en jeu

| Touche | Action |
|--------|--------|
| `↑` `↓` `←` `→` | Déplacement manuel |
| `A` | Activer / désactiver le mode A\* |
| `R` | Activer / désactiver le mode RL |
| `N` | Nouvelle partie |
| `ESC` | Revenir au menu et enregistrer |

> **Note :** Les modes A\* et RL sont mutuellement exclusifs : activer l'un désactive l'autre automatiquement.

---

## Modes de jeu

### Mode A\*

Le serpent calcule à chaque pas le chemin le plus court vers la nourriture en évitant les obstacles et son propre corps. C'est une solution déterministe et optimale en termes de distance.

### Mode RL (Q-Learning)

L'agent apprend une politique de navigation par essais et erreurs. L'état est encodé localement sur 7 bits (128 états possibles), ce qui rend l'apprentissage rapide et la Q-table légère. La politique apprise est sauvegardée dans `models/` et rechargée automatiquement au lancement.

---

## Entraîner un agent RL

```bash
python train_rl.py --grid simple --episodes 2000 --max_steps 5000
```

### Options disponibles

| Option | Valeurs | Description |
|--------|---------|-------------|
| `--grid` | `simple`, `maze`, `both` | Type de grille d'entraînement |
| `--episodes` | entier | Nombre d'épisodes (recommandé : 1 000 – 10 000) |
| `--max_steps` | entier | Limite de pas par épisode |
| `--debug` | — | Active les logs détaillés |

### Sorties générées

- **`logs/rl_train_<grid>.csv`** : métriques d'entraînement (score, récompense, epsilon…)
- **`models/q_table_<grid>.pkl`** : Q-table sérialisée, chargée automatiquement en jeu

---

## Visualiser l'entraînement

```bash
python plot_training.py
```

Génère des graphiques dans `plots/` à partir des CSV produits lors de l'entraînement :

- Courbes d'évolution du score, de la récompense cumulative et d'epsilon.
- Comparaison côte à côte des grilles `simple` et `maze`.

---

## Structure du projet

```
snake-ai/
├── ai/                    # Intelligence artificielle
│   ├── astar.py           #   Algorithme A*
│   ├── rl_agent.py        #   Agent Q-Learning
│   └── rl_controller.py   #   Contrôleur RL en jeu
│
├── game/                  # Logique du jeu
│   ├── grid.py            #   Génération et gestion de la grille
│   ├── snake.py           #   Entité serpent
│   ├── environment.py     #   Environnement RL (états, récompenses)
│   └── renderer.py        #   Rendu Pygame
│
├── database/              # Persistance
│   └── stats_db.py        #   Gestion SQLite des statistiques
│
├── assets/
│   └── sounds/            # Effets sonores
│
├── logs/                  # CSV d'entraînement (générés)
├── models/                # Q-tables sauvegardées (générées)
├── plots/                 # Graphiques générés
├── tests/                 # Tests unitaires
│
├── main.py                # Point d'entrée — jeu
├── train_rl.py            # Script d'entraînement RL
├── plot_training.py       # Script de génération de graphiques
├── requirements.txt       # Dépendances Python
└── README.md
```

---

## Base de données

Les statistiques de chaque partie sont enregistrées dans `database/saves.db` (SQLite).

Le module `database/stats_db.py` expose les fonctions suivantes :

| Fonction | Description |
|----------|-------------|
| `start_game()` | Initialise un enregistrement de partie |
| `end_game(score, duration, algo)` | Finalise et sauvegarde les stats |
| `get_best_scores()` | Récupère les meilleurs scores |
| `get_average_by_algo()` | Calcule les moyennes par algorithme |

La base est créée automatiquement au premier lancement si elle n'existe pas.

---

## 👨‍💻 Développeur
**Ghiles DJENNAD**