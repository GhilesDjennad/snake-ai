from database import stats_db

stats_db.init_db()
conn = stats_db.get_conn()
cur = conn.cursor()
# add few rows
cur.execute("INSERT INTO games(started_at, grid_type, algo, score, steps, duration_ms) VALUES(?,?,?,?,?,?)",('2026-03-07T12:00:00','SIMPLE','A*',5,100,5000))
cur.execute("INSERT INTO games(started_at, grid_type, algo, score, steps, duration_ms) VALUES(?,?,?,?,?,?)",('2026-03-07T12:05:00','MAZE','RL',0,150,6000))
cur.execute("INSERT INTO games(started_at, grid_type, algo, score, steps, duration_ms) VALUES(?,?,?,?,?,?)",('2026-03-07T12:10:00','SIMPLE','RL',3,120,4800))
conn.commit()
print('rows inserted')
astar, rl = stats_db.get_stats_summary()
print('astar', astar)
print('rl', rl)
print('recent', stats_db.get_recent_games())
