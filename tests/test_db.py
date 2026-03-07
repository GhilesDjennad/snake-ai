import os, sys

# ensure project root
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root not in sys.path:
    sys.path.insert(0, root)

from database import stats_db
from datetime import datetime

# remove existing database to start clean
try:
    os.remove(stats_db.DB_PATH)
except FileNotFoundError:
    pass

# create a session and then modify algo before ending
session = stats_db.start_game("SIMPLE", "MANUAL")
# simulate a mode change during game
session.algo = "A*"
stats_db.end_game(session, final_score=5, steps=10)

# now read back the row and ensure algo=="A*"
conn = stats_db.get_conn()
cur = conn.execute("SELECT grid_type, algo, score, steps FROM games WHERE id = ?", (session.game_id,))
row = cur.fetchone()
conn.close()

assert row is not None, "no row found"
assert row[1] == "A*", f"expected algo 'A*' but got {row[1]}"
print("DB algo update test passed")

