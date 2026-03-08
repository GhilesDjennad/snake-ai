# Snake AI Game

**Snake-AI** est un petit projet Python qui met en œuvre un jeu de 
serpent (Snake) enrichi de deux modes d’intelligence artificielle :

- Un mode automatique à base d’algorithme A* (chemin optimal).
- Un mode d’apprentissage par renforcement (Reinforcement Learning)
  utilisant Q‑Learning avec un encodage local de l'état.

Le but est pédagogique : expérimenter avec des algorithmes de recherche
et de RL tout en conservant un code simple et ludique.

---

## 📦 Fonctionnalités

- Jeu Snake classique jouable au clavier.
- Deux types de grilles :
  - **SIMPLE** : murs uniquement en bordure.
  - **OBSTACLES** : grille avec murs internes générés aléatoirement.
- Mode **A*** : le serpent suit un chemin calculé dynamiquement.
- Mode **RL** : apprentissage d’une politique via Q‑Learning (128 états).
- Sauvegarde des statistiques dans une base SQLite (`database/saves.db`).
- Scripts d’entraînement (`train_rl.py`) et de visualisation (`plot_training.py`).
- Tests unitaires simples pour l’agent et l’environnement RL.

---

## ⚙️ Installation

1. **Récupérer le dépôt**

   ```bash
   git clone <repo-url>
   cd snake-ai
   ```

2. **Créer un environnement Python**

   Recommandé : `venv`, `conda`, etc.

   ```bash
   python -m venv venv
   source venv/bin/activate   # macOS / Linux
   .\venv\Scripts\activate    # Windows
   ```

3. **Installer les dépendances**

   ```bash
   pip install pygame matplotlib
   ```

   *(aucun `requirements.txt` n’est fourni mais ces paquets sont les seuls requis).* 

---

## 🎮 Utilisation

### Lancer le jeu

```bash
python main.py
```

Le jeu s’ouvre dans une fenêtre Pygame. Naviguez dans le menu avec les flèches
`UP`/`DOWN`, validez avec `ENTER`.

#### Contrôles en jeu

- Flèches : déplacement manuel
- `A` : activer/désactiver le mode A* (exclusif avec RL)
- `R` : activer/désactiver le mode RL (exclusif avec A*)
- `N` : réinitialiser la partie (nouvelle partie)
- `ESC` : revenir au menu / enregistrer la partie

*(Le jeu utilise désormais des effets sonores : clics d'interface, "manger" et fin de partie. Ils sont chargés depuis `assets/sounds/` et joués automatiquement.)*

---

## 🤖 Entraîner un agent RL

L’agent Q‑Learning s’entraîne sur 1 000 – 10 000 épisodes selon la grille.

```bash
python train_rl.py --grid simple --episodes 2000 --max_steps 5000
```

Options principales :

- `--grid` : `simple`, `maze` ou `both`
- `--episodes` : nombre d’épisodes d’entraînement
- `--max_steps` : limite de pas par épisode
- `--debug` : active les logs détaillés de l’environnement RL

Les métriques sont exportées dans `logs/rl_train_<grid>.csv` et la Q-table
enregistrée dans `models/q_table_<grid>.pkl`.

---

## 📊 Visualiser l'entraînement

```bash
python plot_training.py
```

Génère des graphiques dans `plots/` à partir des CSV produits par l’entraînement.
- Courbes individuelles (score, récompense, epsilon, etc.)
- Comparaisons entre grilles simple et maze

---

## ✅ Tests

Pour vérifier le bon fonctionnement :

```bash
python -m pytest       # si pytest est installé
```

ou exécuter les scripts de test indépendants :

```bash
python tests/test_agent.py
python tests/test_rl_env.py
```

---

## 📁 Structure du projet

```
snake-ai/
├── ai/                    # Intelligence artificielle (A*, Q‑learning, RL controller)
├── game/                  # Logique du jeu (grille, snake, environnement, rendu, etc.)
├── database/              # Gestion des statistiques SQLite
├── logs/                  # CSV d’entraînement
├── models/                # Q-tables sauvegardées
├── plots/                 # Graphiques générés
├── tests/                 # Scripts de test
├── main.py                # Point d’entrée du jeu
├── train_rl.py            # Script d’entraînement RL
├── plot_training.py       # Script de génération de graphes
└── README.md              # Ce fichier
```

Chaque module est documenté en interne avec des docstrings et des commentaires
pour faciliter la lecture.

---

## 🛠️ Base de données

Les parties sont enregistrées dans `database/saves.db`. Les fonctions
`start_game` / `end_game` (dans `database/stats_db.py`) gèrent la création de la
table et la mise à jour des statistiques (score, durée, algorithme). Des
fonctions utilitaires permettent de récupérer les meilleurs scores ou
des moyennes par algorithme.

---

## 💡 Notes & idées futures

- Ajouter d’autres obstacles (bombes, murs mobiles…)
- Expérimenter avec d’autres structures d’état pour le RL
- Interface web / export des données en JSON

---

## 📝 Licence

Ce projet est libre, utilisez-le comme bon vous semble. Les commentaires et
licences existants dans le code s’appliquent.
