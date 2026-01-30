# Q-Learning  Snake 🐍
---
## 1. Introduction au Q-Learning

### 1.1 Qu'est-ce que le Q-Learning ?

Le **Q-Learning** est un algorithme d'apprentissage par renforcement qui permet à un agent (notre serpent) d'apprendre la meilleure stratégie en **essayant et en se trompant**.

**Principe clé** :
> L'agent ne connaît pas les règles du jeu au départ. Il apprend en recevant des récompenses (positives ou négatives) après chaque action.

### 1.2 Les 4 composants essentiels

| Composant | Description | Exemple dans Snake |
|-----------|-------------|-------------------|
| **État (State)** | Ce que le serpent perçoit | Dangers autour + position nourriture |
| **Action** | Ce que le serpent peut faire | Aller tout droit, tourner à gauche/droite |
| **Récompense (Reward)** | Feedback après une action | +10 pour manger, -10 pour mourir |
| **Q-Table** | Mémoire de l'agent | Tableau qui stocke la valeur de chaque (état, action) |

### 1.3 Objectif du Q-Learning

🎯 **Trouver la politique optimale** : pour chaque état, quelle est la meilleure action à prendre pour maximiser les récompenses à long terme ?

---

## 2. Les États (State) en Q-Learning – Snake 🐍

### 2.1 Qu'est-ce qu'un état ?

Un **état** représente **ce que le serpent "perçoit" du monde à un instant donné**.

En Q-Learning, l'agent **ne voit pas la grille entière comme nous**.  
Il prend une décision **uniquement à partir de l'état courant**.

👉 **Formellement** :
> Un état = toutes les informations nécessaires pour choisir une action intelligente.

**Impact de la qualité de l'état :**
- ❌ **Mal défini** → l'agent n'apprend rien
- ⚠️ **Trop complexe** → apprentissage très lent (des millions d'épisodes)
- ✅ **Bien choisi** → apprentissage rapide et efficace

---

### 2.2 Erreur classique à éviter ❌

❌ **Donner toute la grille comme état**

**Exemple de ce qu'il NE faut PAS faire :**
```python
# ❌ MAUVAIS ÉTAT
state = {
    'position_exacte_serpent': [(5,3), (5,2), (5,1), (5,0)],
    'position_exacte_nourriture': (10, 8),
    'taille_grille': (20, 20),
    'toutes_les_cellules': [...]
}
```

**➡️ Problème :**
- Nombre d'états **astronomique** (plusieurs millions)
- Q-table **impossible à remplir** complètement
- Apprentissage qui prendrait **des années**

**Exemple concret :**
- Grille 20×20 = 400 positions possibles pour la tête
- ×400 positions pour la nourriture
- ×plusieurs milliers de configurations du corps
- = **plusieurs milliards d'états différents** 😱

👉 **Conclusion** :
> En Q-Learning, on **simplifie la perception**, pas la réalité.

---

### 2.3 Principe fondamental 🔑

Un bon état doit être :

| Critère | Explication | Pourquoi c'est important |
|---------|-------------|-------------------------|
| **Local** | Ce qui est autour de la tête | Pas besoin de voir toute la grille |
| **Discret** | Valeurs binaires ou catégoriques | Facilite le stockage dans la Q-table |
| **Indépendant** | Ne dépend pas de la taille de la grille | Généralisation possible |
| **Suffisant** | Contient assez d'infos pour survivre | L'agent peut prendre de bonnes décisions |

👉 Le serpent **n'a pas besoin de tout voir**, seulement de :
- ✅ Ce qui est **dangereux** (murs, son propre corps)
- ✅ Où se trouve la **nourriture** (direction approximative)

---

### 2.4 L'état minimal pour Snake (recommandé)

On définit l'état à partir de **la tête du serpent uniquement**.

#### 2.4.1 Dangers autour de la tête (3 valeurs binaires)

On regarde **3 directions relatives** à la direction actuelle :
- **Devant** (straight)
- **À gauche** (left)
- **À droite** (right)

Pour chaque direction :
- `1` → **danger** (mur ou corps du serpent)
- `0` → **libre** (case vide)

**Exemple visuel :**

```text
# # # # # # # #
#   F   F   N #     F = Food (nourriture)
#   ← S ↑     #     S = Snake head (tête)
#     ■ ■     #     ■ = Snake body (corps)
# # # # # # # #     # = Wall (mur)

Direction actuelle : UP (↑)

Devant (UP)    : 0 (libre)
Gauche (LEFT)  : 1 (danger : mur proche)
Droite (RIGHT) : 1 (danger : corps du serpent)

État partiel : danger_front=0, danger_left=1, danger_right=1
```

#### 2.4.2 Direction de la nourriture (2 valeurs binaires)

On simplifie la position de la nourriture en 2 informations binaires :

**Axe horizontal :**
- `food_left = 1` si nourriture à gauche de la tête
- `food_left = 0` sinon

**Axe vertical :**
- `food_up = 1` si nourriture au-dessus de la tête
- `food_up = 0` sinon

**Exemple :**

```text
# # # # # # # #
#   F         #     Nourriture en (2,1)
#             #     Tête en (4,3)
#       S     #     
# # # # # # # #

food_left = 1  (2 < 4 : nourriture est à gauche)
food_up   = 1  (1 < 3 : nourriture est en haut)
```

**Note importante :**
> On ne donne PAS les coordonnées exactes ! Juste la direction générale.

#### 2.4.3 État complet

L'état final combine **5 valeurs binaires** :

```python
state = (
    danger_front,   # 0 ou 1
    danger_left,    # 0 ou 1
    danger_right,   # 0 ou 1
    food_left,      # 0 ou 1
    food_up         # 0 ou 1
)
```

**Nombre total d'états possibles :**
```
2^5 = 32 états différents
```

✅ **C'est gérable !** La Q-table aura seulement 32 lignes.

#### 2.4.4 Exemple complet

```text
# # # # # # # # # #
# F               #
#   ■ ■ ■         #
#   ■   ■         #
#   ■ → S         #
# # # # # # # # # #

Direction : RIGHT
Tête en (7, 4)
Nourriture en (1, 1)

Calculs :
- danger_front = 0  (case (8,4) libre)
- danger_left  = 1  (case (7,3) = corps)
- danger_right = 1  (case (7,5) proche du mur)
- food_left    = 1  (1 < 7)
- food_up      = 1  (1 < 4)

État = (0, 1, 1, 1, 1)
```

---

### 2.5 États alternatifs (optionnels)

Si les performances ne sont pas satisfaisantes, on peut **enrichir l'état** :

#### Option A : Ajouter la direction actuelle
```python
state = (
    danger_front, danger_left, danger_right,
    food_left, food_up,
    direction  # 0=UP, 1=RIGHT, 2=DOWN, 3=LEFT
)
# Nombre d'états : 2^5 × 4 = 128
```

#### Option B : Vérifier les dangers à 2 cases
```python
state = (
    danger_front_1, danger_front_2,  # danger immédiat et à 2 cases
    danger_left, danger_right,
    food_left, food_up
)
# Nombre d'états : 2^6 = 64
```

⚠️ **Attention** : plus l'état est complexe, plus l'apprentissage est long !

---

### 2.6 Récapitulatif : États

| Approche | Nombre d'états | Vitesse d'apprentissage | Performances |
|----------|----------------|------------------------|--------------|
| Grille complète | Plusieurs millions | ❌ Très lent | ⚠️ Jamais complet |
| État minimal (5 bits) | 32 | ✅ Rapide | ✅ Bon |
| État enrichi (6-8 bits) | 64-256 | ⚠️ Moyen | ✅✅ Meilleur |

**Recommandation pour débuter :** commencez avec l'état minimal (5 bits) !

---

## 3. Les Actions en Q-Learning – Snake 🐍

### 3.1 Qu'est-ce qu'une action ?

Une **action** est une **décision** que le serpent peut prendre à chaque étape.

Dans Snake, l'action détermine la **nouvelle direction** du serpent.

### 3.2 Actions absolues vs Actions relatives

#### ❌ Actions absolues (à éviter)

```python
actions = ['UP', 'DOWN', 'LEFT', 'RIGHT']  # 4 actions
```

**Problème :**
- Si le serpent va vers la droite (RIGHT), l'action "LEFT" le tue instantanément (demi-tour)
- L'agent doit apprendre que certaines actions sont interdites selon le contexte
- Apprentissage plus complexe

#### ✅ Actions relatives (recommandé)

```python
actions = ['STRAIGHT', 'LEFT', 'RIGHT']  # 3 actions
```

**Avantage :**
- Les actions sont **relatives à la direction actuelle**
- **Pas de demi-tour possible** (sauf si ajouté explicitement)
- **Toujours 3 choix valides**, quelle que soit la direction
- Apprentissage simplifié

---

### 3.3 Définition des actions relatives

| Action | Code | Description |
|--------|------|-------------|
| **Straight** | 0 | Continuer tout droit |
| **Left** | 1 | Tourner à gauche (relativement) |
| **Right** | 2 | Tourner à droite (relativement) |

---

### 3.4 Exemples de conversion

#### Exemple 1 : Direction actuelle = RIGHT

| Action choisie | Nouvelle direction | Explication |
|----------------|-------------------|-------------|
| STRAIGHT (0) | RIGHT | Continue à droite |
| LEFT (1) | UP | Tourne à gauche → monte |
| RIGHT (2) | DOWN | Tourne à droite → descend |

#### Exemple 2 : Direction actuelle = UP

| Action choisie | Nouvelle direction | Explication |
|----------------|-------------------|-------------|
| STRAIGHT (0) | UP | Continue vers le haut |
| LEFT (1) | LEFT | Tourne à gauche |
| RIGHT (2) | RIGHT | Tourne à droite |

#### Exemple 3 : Direction actuelle = LEFT

| Action choisie | Nouvelle direction | Explication |
|----------------|-------------------|-------------|
| STRAIGHT (0) | LEFT | Continue à gauche |
| LEFT (1) | DOWN | Tourne à gauche → descend |
| RIGHT (2) | UP | Tourne à droite → monte |

#### Exemple 4 : Direction actuelle = DOWN

| Action choisie | Nouvelle direction | Explication |
|----------------|-------------------|-------------|
| STRAIGHT (0) | DOWN | Continue vers le bas |
| LEFT (1) | RIGHT | Tourne à gauche → va à droite |
| RIGHT (2) | LEFT | Tourne à droite → va à gauche |

---

### 3.5 Implémentation en code

```python
# Directions absolues
UP = 0
RIGHT = 1
DOWN = 2
LEFT = 3

# Actions relatives
STRAIGHT = 0
TURN_LEFT = 1
TURN_RIGHT = 2

def get_new_direction(current_direction, action):
    """
    Convertit une action relative en nouvelle direction absolue.
    """
    if action == STRAIGHT:
        return current_direction
    
    elif action == TURN_LEFT:
        # Tourner à gauche = -1 en modulo 4
        return (current_direction - 1) % 4
    
    elif action == TURN_RIGHT:
        # Tourner à droite = +1 en modulo 4
        return (current_direction + 1) % 4

# Exemple d'utilisation
current_dir = RIGHT  # 1
action = TURN_LEFT   # 1

new_dir = get_new_direction(current_dir, action)
print(new_dir)  # Résultat : 0 (UP)
```

---

### 3.6 Actions et demi-tour

**Question :** Doit-on autoriser le serpent à faire demi-tour ?

**Réponse courte :** Non, ce n'est généralement pas nécessaire.

**Explications :**

| Approche | Avantages | Inconvénients |
|----------|-----------|---------------|
| **Sans demi-tour** (3 actions) | Simple, évite les morts stupides | Le serpent peut se bloquer dans un coin |
| **Avec demi-tour** (4 actions) | Plus de liberté théorique | Mort instantanée si mal utilisé, apprentissage plus long |

**Recommandation :**
> Commencez avec 3 actions (sans demi-tour). La pénalité "game over" suffit pour que l'agent apprenne à éviter les impasses.

Si vraiment nécessaire, vous pouvez ajouter :

```python
actions = ['STRAIGHT', 'LEFT', 'RIGHT', 'U_TURN']  # 4 actions (optionnel)
```

Mais l'agent recevra une **forte pénalité négative** (-100) s'il se mange lui-même.

---

### 3.7 Résumé : Actions

✅ **Actions recommandées :**
```python
STRAIGHT = 0  # Continuer tout droit
LEFT     = 1  # Tourner à gauche (relativement)
RIGHT    = 2  # Tourner à droite (relativement)
```

🔑 **Points clés :**
- Actions **relatives** à la direction actuelle
- **3 actions** uniquement (pas de demi-tour par défaut)
- Conversion vers directions absolues via modulo 4
- Q-learning choisira l'action optimale selon la Q-table

---

## 4. Les Récompenses (Rewards)

### 4.1 Principe

Les **récompenses** guident l'apprentissage de l'agent.

> Récompense positive = "Continue comme ça !"  
> Récompense négative = "Évite de faire ça !"

### 4.2 Système de récompenses recommandé

| Événement | Récompense | Justification |
|-----------|-----------|---------------|
| 🍎 Manger la nourriture | **+10** | Objectif principal |
| 💀 Mourir (mur/corps) | **-10** | À éviter absolument |
| 👣 Pas normal | **-0.01** | Pénalise la lenteur |
| 🎯 Se rapprocher de la nourriture | **+0.1** (optionnel) | Encourage la bonne direction |
| 🔄 S'éloigner de la nourriture | **-0.1** (optionnel) | Décourage les mauvais choix |

**Exemple de code :**

```python
def get_reward(event):
    if event == 'eat_food':
        return 10
    elif event == 'die':
        return -10
    elif event == 'closer_to_food':
        return 0.1
    elif event == 'farther_from_food':
        return -0.1
    else:  # step normal
        return -0.01
```

---

## 5. La Q-Table

### 5.1 Qu'est-ce que la Q-Table ?

La **Q-Table** est la **mémoire** de l'agent. Elle stocke la "qualité" (Q-value) de chaque combinaison (état, action).

**Format :**

| État | STRAIGHT | LEFT | RIGHT |
|------|----------|------|-------|
| (0,0,0,0,0) | 0.5 | -0.2 | 1.3 |
| (0,0,0,0,1) | 0.8 | 0.4 | -0.1 |
| (0,0,0,1,0) | ... | ... | ... |

**Interprétation :**
> La Q-value indique "à quel point cette action est bonne dans cet état".

### 5.2 Initialisation

Au départ, la Q-table est **vide** (toutes les valeurs = 0).

```python
Q = {}  # Dictionnaire vide

# Lors du premier accès à un état inconnu
if state not in Q:
    Q[state] = [0, 0, 0]  # [STRAIGHT, LEFT, RIGHT]
```

---

## 6. L'Algorithme de Q-Learning

### 6.1 Formule de mise à jour

À chaque action, on met à jour la Q-value avec cette formule :

```
Q(s, a) = Q(s, a) + α × [R + γ × max(Q(s', a')) - Q(s, a)]
```

**Légende :**
- `s` = état actuel
- `a` = action choisie
- `s'` = nouvel état (après l'action)
- `R` = récompense reçue
- `α` = learning rate (taux d'apprentissage, ex: 0.1)
- `γ` = discount factor (facteur de réduction, ex: 0.9)

### 6.2 Exploration vs Exploitation (ε-greedy)

**Dilemme :**
- **Exploitation** : choisir la meilleure action connue
- **Exploration** : essayer de nouvelles actions

**Solution : stratégie ε-greedy**

```python
import random

epsilon = 0.1  # 10% d'exploration

if random.random() < epsilon:
    action = random.choice([0, 1, 2])  # Exploration
else:
    action = argmax(Q[state])  # Exploitation (meilleure Q-value)
```

**Recommandation :** commencez avec `ε = 1.0` (exploration totale) et diminuez progressivement jusqu'à `0.01`.

---

## 7. Implémentation pratique

### 7.1 Pseudo-code complet

```python
# Initialisation
Q = {}  # Q-table vide
alpha = 0.1  # Learning rate
gamma = 0.9  # Discount factor
epsilon = 1.0  # Exploration rate (décroissante)

for episode in range(NUM_EPISODES):
    
    # Réinitialiser le jeu
    state = get_initial_state()
    done = False
    
    while not done:
        
        # Choisir une action (ε-greedy)
        if random.random() < epsilon:
            action = random.choice([0, 1, 2])
        else:
            action = argmax(Q[state])
        
        # Exécuter l'action
        next_state, reward, done = step(action)
        
        # Mettre à jour la Q-table
        if state not in Q:
            Q[state] = [0, 0, 0]
        if next_state not in Q:
            Q[next_state] = [0, 0, 0]
        
        old_value = Q[state][action]
        next_max = max(Q[next_state])
        
        # Formule de Q-learning
        Q[state][action] = old_value + alpha * (reward + gamma * next_max - old_value)
        
        # Passer à l'état suivant
        state = next_state
    
    # Diminuer epsilon (moins d'exploration au fil du temps)
    epsilon = max(0.01, epsilon * 0.995)
```

### 7.2 Hyperparamètres recommandés

| Paramètre | Valeur recommandée | Explication |
|-----------|-------------------|-------------|
| `alpha` (learning rate) | 0.1 - 0.3 | Vitesse d'apprentissage |
| `gamma` (discount) | 0.9 - 0.95 | Importance du futur |
| `epsilon` initial | 1.0 | Exploration totale au début |
| `epsilon` final | 0.01 | 1% d'exploration à la fin |
| `epsilon_decay` | 0.995 | Décroissance progressive |
| Episodes | 5000 - 10000 | Nombre de parties à jouer |

### 7.3 Conseils pour le débogage

✅ **Bonnes pratiques :**

1. **Afficher les statistiques** toutes les 100 épisodes :
   - Score moyen
   - Nombre de morts
   - Taille de la Q-table

2. **Sauvegarder la Q-table** régulièrement :
   ```python
   import pickle
   
   with open('q_table.pkl', 'wb') as f:
       pickle.dump(Q, f)
   ```

3. **Visualiser l'apprentissage** :
   - Graphique : score en fonction des épisodes
   - Détection de stagnation

4. **Tester l'agent entraîné** :
   ```python
   epsilon = 0  # Pas d'exploration, seulement exploitation
   # Jouer quelques parties pour voir les performances
   ```

---

## Résumé ultra-compact 🎯

| Composant | Valeur recommandée |
|-----------|-------------------|
| **État** | 5 bits : (danger_front, danger_left, danger_right, food_left, food_up) |
| **Actions** | 3 actions : STRAIGHT, LEFT, RIGHT (relatives) |
| **Récompenses** | +10 (manger), -10 (mourir), -0.01 (pas normal) |
| **Q-Table** | Dictionnaire : {état: [Q(STRAIGHT), Q(LEFT), Q(RIGHT)]} |
| **Alpha** | 0.1 - 0.3 |
| **Gamma** | 0.9 - 0.95 |
| **Epsilon** | 1.0 → 0.01 (décroissant) |
| **Episodes** | 5000 - 10000 |

