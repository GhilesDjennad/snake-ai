## 🧠 1. C’est quoi le RL (cas du Snake)

Avec le **Q-Learning**, ton serpent :

- **Observe** son environnement (vision locale)
- **Choisit une action**
- **Agit**
- **Reçoit une récompense**
- **Apprend de ses erreurs**

👉 Contrairement à A\*, il **ne connaît pas le chemin**.  
Il apprend par **essais / erreurs** sur beaucoup de parties.

---

## 🔁 2. La boucle fondamentale du RL (épisode)

Chaque partie = **1 épisode**

> Reset()
> Tant que pas terminé :
>
> > Observer état S
> > Choisir action A
> > Exécuter A
> > Observer récompense R
> > Observer nouvel état S'
> > Mettre à jour Q(S, A)

Dans ton Snake :

- Début d’épisode → serpent immobile
- Fin d’épisode → collision ou blocage

---

## 🧩 3. L’état (State) – vision locale (128 états)

C’est **le cœur de ton approche**.

Au lieu de dire :

> “le serpent est en (x, y) sur une grille 40×40”

Tu dis :

> “qu’est-ce que le serpent voit autour de sa tête”

### Typiquement :

- 🔴 danger devant / gauche / droite (mur ou corps)
- 🍎 position relative de la nourriture
- ➡️ direction actuelle du serpent

Ces infos sont :

- **Discrètes**
- **Indépendantes de la taille de la grille**
- Combinables → **128 états**

👉 C’est ce qui rend ton RL faisable.

### Exemple d’état possible :

- Danger devant : **oui**
- Danger à gauche : **non**
- Danger à droite : **oui**
- Nourriture à gauche de la tête
- Direction actuelle du serpent : **vers le haut**

Cet état décrit une situation locale précise :

> Le serpent avance vers le haut, il ne peut pas continuer tout droit ni tourner à droite sans collision, et la nourriture se situe sur sa gauche.

Ce type de représentation permet de regrouper de nombreuses situations globales différentes sous un même état local, ce qui réduit fortement l’espace d’états et rend l’apprentissage possible sur de grandes grilles.

---

## 🎮 4. Les actions (Action space)

Très simple :

- Aller **tout droit**
- Tourner **à gauche**
- Tourner **à droite**

👉 Pas besoin de haut/bas/gauche/droite absolus  
➡️ actions **relatives à la direction actuelle**

C’est plus stable et plus intelligent.

---

## 🎁 5. La récompense (Reward)

La récompense dit au serpent :

> “ça, c’était bien” ou “ça, c’était nul”

Dans ton cas (très bon choix) :

- 🍎 Manger → **+10**
- 💀 Collision → **-10**
- 🚶 Avancer sans manger → **-1**
- 📉 Se rapprocher / S’éloigner de la nourriture → **+1**

👉 La reward **guide le comportement**, pas le chemin.

---

## 📈 6. La Q-table (mémoire du serpent)

La Q-table est une table :

> Q[state][action] = qualité de cette action dans cet état

Au début :

- Tout vaut 0
- Le serpent est “idiot”

Avec l’entraînement :

- Les bonnes actions montent
- Les mauvaises chutent

---

## 🧮 7. Mise à jour Q-Learning

À chaque pas :

> Q(s, a) ← Q(s, a) + α [ r + γ max Q(s', a') − Q(s, a) ]

### 👉 Signification de chaque élément :

- **Q(s, a)**  
  Valeur actuelle estimée pour effectuer l’action _a_ dans l’état _s_.

- **α (alpha)** – Taux d’apprentissage  
  Contrôle la vitesse à laquelle le serpent apprend.  
  Une valeur élevée permet un apprentissage rapide mais instable, une valeur faible rend l’apprentissage plus lent mais plus stable.

- **r (reward)** – Récompense immédiate  
  Valeur reçue après avoir effectué l’action.

- **γ (gamma)** – Facteur de discount  
  Mesure l’importance des récompenses futures.  
  Plus γ est proche de 1, plus le serpent prend en compte le futur.

- **max Q(s', a')**  
  Meilleure valeur possible parmi toutes les actions disponibles dans le nouvel état _s'_.

### Interprétation intuitive :

La formule corrige la valeur actuelle de l’action en fonction :

- De la récompense immédiate reçue
- De la meilleure récompense attendue dans le futur

Ainsi, le serpent apprend progressivement quelles actions sont les plus bénéfiques dans chaque situation locale.

---

## 🎯 8. Exploration vs exploitation

Le serpent doit :

- parfois **tester au hasard** (explorer)
- parfois **jouer intelligemment** (exploiter)

C’est le fameux **ε-greedy** :

- ε élevé au début → Exploration
- ε diminue → Comportement intelligent

---

# Ce que j'ai fais jusqu'à maintenant

## 🧠 1. Classe `QLearningAgent` (ai/q_learning.py)

L'agent constitue le "cerveau" du serpent. Il apprend par essais et erreurs.

- **Initialisation** : Contient les hyperparamètres `alpha` (apprentissage), `gamma` (prévision) et `epsilon` (exploration).
- **La Q-Table** : Un dictionnaire qui stocke la "qualité" de chaque action pour chaque état rencontré.
- **`get_state`** : Récupère la perception de l'agent sur 7 bits (128 combinaisons) :
  - **3 bits de danger** : Mur ou corps (Devant, Gauche, Droite).
  - **4 bits de nourriture** : Position relative de la pomme (Haut, Bas, Gauche, Droite).
- **`choose_action`** : Utilise la stratégie **Epsilon-Greedy** pour alterner entre exploration aléatoire et exploitation des connaissances.
- **`get_move_from_action`** : Traduit l'action choisie (0, 1, 2) en vecteurs de déplacement absolus `(dx, dy)`.
- **`update`** : Implémente l'**Équation de Bellman** pour mettre à jour la Q-Table après chaque action.
- **Sauvegarde/Chargement** : Utilisation de `pickle` pour enregistrer le modèle dans des fichiers `.pkl`.

---

## 🌍 2. Moteur de Jeu (`game/environment.py`)

L'environnement a été adapté pour fournir un feedback constant à l'IA.

- **`get_distance_to_food`** : Calcule la distance de Manhattan entre la tête et la nourriture.
- **`step_rl`** : Nouvelle méthode de contrôle dédiée à l'IA qui retourne un **Reward** :
  - **Collision** : `-10` (Punition maximale).
  - **Manger** : `+10` (Récompense maximale).
  - **Se rapprocher** : `+1`.
  - **S'éloigner** : `-1`.
  - **Malus de survie** : `-0.1` par mouvement pour éviter les boucles infinies.

---

## 🚀 3. Système d'Entraînement (`train.py`)

Un nouveau point d'entrée pour forger l'intelligence du serpent.

- **Mode "Headless"** : Entraînement sans interface graphique pour une vitesse de calcul maximale.
- **Epsilon Decay** : Passage progressif d'un comportement 100% aléatoire (ε=1.0) à un comportement optimisé (ε=0.01).
- **Sauvegardes régulières** : Automatisation de la création de points de sauvegarde tous les 1000 épisodes (`snake_model_ep1000.pkl`, `snake_model_ep2000.pkl`, etc.).
- **Détection de convergence** :
  - Calcul du **score moyen** sur une fenêtre glissante de 100 épisodes.
  - **Arrêt automatique** si aucune amélioration significative (> 0.5 point) pendant 2000 épisodes consécutifs.
  - Affichage en temps réel : Score moyen, Epsilon, Épisodes sans amélioration.
- **Messages de fin** :
  - **Convergence détectée** : Affiche les statistiques finales (épisode d'arrêt, score moyen, meilleur score, epsilon final, nombre d'états dans la Q-Table).
  - **Maximum d'épisodes atteint** : Si les 10 000 épisodes sont complétés sans convergence formelle (amélioration continue très lente).
- **Sauvegarde finale** : Modèle enregistré dans `snake_model_final.pkl` à la fin de l'entraînement.
- **Notifications d'amélioration** : Alerte automatique lorsqu'un nouveau meilleur score moyen est atteint.

### Paramètres de convergence

| Paramètre               | Valeur | Signification                                               |
| ----------------------- | ------ | ----------------------------------------------------------- |
| `window_size`           | 100    | Taille de la fenêtre pour calculer le score moyen           |
| `patience`              | 2000   | Nombre d'épisodes sans amélioration avant arrêt automatique |
| `improvement_threshold` | 0.5    | Amélioration minimale requise pour considérer un progrès    |
| `max_episodes`          | 10000  | Nombre maximum d'épisodes d'entraînement                    |

### Critères de réussite

- **Score moyen > 15** : Agent performant, prêt à l'utilisation
- **Score moyen 10-15** : Bon niveau, peut être amélioré avec plus d'épisodes
- **Score moyen < 5** : Problème détecté, nécessite un débogage

---

## 📂 4. Organisation du Projet

- **`train.py`** : Placé à la racine pour lancer les sessions d'apprentissage.
- **Dossier `models/`** : Création d'un répertoire dédié au stockage des fichiers `.pkl` (modèles finaux et intermédiaires).
