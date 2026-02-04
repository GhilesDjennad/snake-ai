## 🧠 1. C’est quoi le RL dans ton Snake (idée globale)

Avec le **Q-Learning**, ton serpent :
- **Observe** son environnement (vision locale)
- **Choisit une action**
- **Agit**
- **Reçoit une récompense**
- **Apprend de ses erreurs**

👉 Contrairement à A*, il **ne connaît pas le chemin**.  
Il apprend par **essais / erreurs** sur beaucoup de parties.

---

## 🔁 2. La boucle fondamentale du RL (épisode)

Chaque partie = **1 épisode**

> Reset()
> Tant que pas terminé :
>> Observer état S
>> Choisir action A
>> Exécuter A
>> Observer récompense R
>> Observer nouvel état S'
>> Mettre à jour Q(S, A)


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
- 🚶 Avancer sans manger →  **-1**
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
  Valeur actuelle estimée pour effectuer l’action *a* dans l’état *s*.

- **α (alpha)** – Taux d’apprentissage  
  Contrôle la vitesse à laquelle le serpent apprend.  
  Une valeur élevée permet un apprentissage rapide mais instable, une valeur faible rend l’apprentissage plus lent mais plus stable.

- **r (reward)** – Récompense immédiate  
  Valeur reçue après avoir effectué l’action.

- **γ (gamma)** – Facteur de discount  
  Mesure l’importance des récompenses futures.  
  Plus γ est proche de 1, plus le serpent prend en compte le futur.

- **max Q(s', a')**  
  Meilleure valeur possible parmi toutes les actions disponibles dans le nouvel état *s'*.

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

## 📝 Étapes pour mettre en place le Q-Learning

### 1. Définir l’environnement RL
- Identifier les états initiaux et terminaux
- Déterminer quand un épisode commence et se termine
- Associer les collisions et blocages à des états terminaux

### 2. Définir l’espace des états
- Choisir les informations locales observées autour de la tête
- Combiner ces informations pour obtenir un nombre fini d’états (128)
- S’assurer que les états sont indépendants de la taille de la grille

### 3. Définir l’espace des actions
- Actions relatives à la direction actuelle du serpent
- Garantir que chaque action est toujours valide conceptuellement

### 4. Concevoir la fonction de récompense
- Récompenser la prise de nourriture
- Pénaliser les collisions
- Ajouter de légers bonus/malus pour guider le mouvement

### 5. Initialiser la Q-table
- Créer une table associant chaque état à chaque action
- Initialiser toutes les valeurs à zéro

### 6. Implémenter la politique d’exploration
- Utiliser une stratégie ε-greedy
- Réduire progressivement ε au fil des épisodes

### 7. Entraîner l’agent
- Lancer un grand nombre d’épisodes
- Mettre à jour la Q-table à chaque action
- Observer l’évolution des performances

### 8. Évaluer le comportement appris
- Désactiver l’exploration
- Tester l’agent sur différents types de grilles
- Comparer les résultats avec le mode A*
