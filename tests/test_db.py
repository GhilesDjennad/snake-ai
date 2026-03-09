import os, sys

root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root not in sys.path:
    sys.path.insert(0, root)

# Import du module de gestion de la base de données des statistiques.
from database import stats_db

# Suppression de la base de données existante afin de repartir
# d'un état propre pour ce test.
try:
    os.remove(stats_db.DB_PATH)

# Si le fichier n'existe pas, on ignore simplement l'erreur.
except FileNotFoundError:
    pass


# Démarre une nouvelle session de jeu dans la base de données.
# Les paramètres indiquent le type de grille et le mode de jeu.
session = stats_db.start_game("SIMPLE", "MANUAL")

# Mise à jour manuelle de l'algorithme utilisé dans cette session.
session.algo = "A*"

# Termine la session de jeu en enregistrant le score final
# ainsi que le nombre d'étapes effectuées.
stats_db.end_game(session, final_score=5, steps=10)


# Récupération d'une connexion à la base de données.
conn = stats_db.get_conn()

# Exécution d'une requête SQL pour récupérer les informations
# de la partie qui vient d'être enregistrée.
cur = conn.execute(
    "SELECT grid_type, algo, score, steps FROM games WHERE id = ?",
    (session.game_id,)
)

# Récupère la première ligne du résultat.
row = cur.fetchone()

# Fermeture de la connexion à la base de données.
conn.close()

# Vérifie qu'une ligne a bien été trouvée dans la base.
assert row is not None, "no row found"

# Vérifie que l'algorithme enregistré correspond bien à "A*".
assert row[1] == "A*", f"expected algo 'A*' but got {row[1]}"

# Message affiché si le test est réussi.
print("DB algo update test passed")