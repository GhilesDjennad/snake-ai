"""
Génère des graphes de comparaison depuis la base de données SQLite du Snake Game.

Usage :
-------
    python compare_data.py

Les graphes sont sauvegardés dans le dossier `graphs/` à la racine du projet.

Dépendances :
-------------
    pip install matplotlib
"""

import os
import sqlite3
from datetime import datetime
from typing import List, Tuple, Optional
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from matplotlib.ticker import MaxNLocator
import numpy as np

matplotlib.rcParams["font.family"] = "DejaVu Sans"
matplotlib.rcParams["axes.spines.top"] = False
matplotlib.rcParams["axes.spines.right"] = False

# =============================================================================
# Configuration
# =============================================================================

DB_PATH = "database/saves.db"
OUTPUT_DIR = "compare_graphes"

COLORS = {
    "MANUAL": "#4A90D9",
    "A*":     "#E87040",
    "RL":     "#5BAD6F",
    "SIMPLE":    "#9B59B6",
    "OBSTACLES": "#E74C3C",
}

ALGO_ORDER = ["MANUAL", "A*", "RL"]

# =============================================================================
# Connexion SQLite
# =============================================================================

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def check_db() -> bool:
    if not os.path.exists(DB_PATH):
        print(f"[ERREUR] Base de données introuvable : {DB_PATH}")
        return False
    with get_conn() as conn:
        cur = conn.execute("SELECT COUNT(*) FROM games")
        count = cur.fetchone()[0]
        if count == 0:
            print("[AVERTISSEMENT] La base de données est vide, aucun graphe ne sera généré.")
            return False
        print(f"[INFO] {count} partie(s) trouvée(s) dans la base.")
    return True


# =============================================================================
# Récupération des données
# =============================================================================

def fetch_all() -> List[sqlite3.Row]:
    with get_conn() as conn:
        cur = conn.execute("""
            SELECT id, algo, grid_type, score, steps, duration_ms, started_at
            FROM games
            ORDER BY id ASC
        """)
        return cur.fetchall()


def fetch_by_algo(algo: str) -> List[sqlite3.Row]:
    with get_conn() as conn:
        cur = conn.execute("""
            SELECT id, algo, grid_type, score, steps, duration_ms, started_at
            FROM games
            WHERE algo = ?
            ORDER BY id ASC
        """, (algo,))
        return cur.fetchall()


def fetch_algos_present() -> List[str]:
    with get_conn() as conn:
        cur = conn.execute("SELECT DISTINCT algo FROM games")
        algos = [r[0] for r in cur.fetchall()]
    return [a for a in ALGO_ORDER if a in algos]


def fetch_grid_types() -> List[str]:
    with get_conn() as conn:
        cur = conn.execute("SELECT DISTINCT grid_type FROM games")
        return [r[0] for r in cur.fetchall()]


# =============================================================================
# Utilitaires graphiques
# =============================================================================

def save_fig(fig: plt.Figure, name: str):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, f"{name}.png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    print(f"  [OK] Graphe sauvegardé : {path}")
    plt.close(fig)


def algo_color(algo: str) -> str:
    return COLORS.get(algo, "#888888")


def _bar_label(ax, bars, fmt="{:.1f}"):
    """Ajoute les valeurs au dessus des barres."""
    for bar in bars:
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + max(h * 0.02, 0.3),
            fmt.format(h),
            ha="center", va="bottom", fontsize=8, color="#444444"
        )


# =============================================================================
# Graphe 1 : Score moyen par algorithme
# =============================================================================

def graph_avg_score_by_algo(rows: List[sqlite3.Row]):
    print("\n[1/7] Score moyen par algorithme...")
    algos = fetch_algos_present()
    if not algos:
        print("  [SKIP] Aucune donnée.")
        return

    avgs, counts = [], []
    for algo in algos:
        scores = [r["score"] for r in rows if r["algo"] == algo]
        avgs.append(np.mean(scores) if scores else 0)
        counts.append(len(scores))

    fig, ax = plt.subplots(figsize=(7, 5))
    fig.patch.set_facecolor("#FAFAFA")
    ax.set_facecolor("#FAFAFA")

    colors = [algo_color(a) for a in algos]
    bars = ax.bar(algos, avgs, color=colors, width=0.5, zorder=3)
    _bar_label(ax, bars)

    ax.set_title("Score moyen par algorithme", fontsize=14, fontweight="bold", pad=12)
    ax.set_ylabel("Score moyen")
    ax.set_xlabel("Algorithme")
    ax.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))

    # Annotations : nombre de parties
    for i, (algo, n) in enumerate(zip(algos, counts)):
        ax.text(i, -max(avgs) * 0.08, f"n={n}", ha="center", fontsize=8, color="#666666")

    save_fig(fig, "01_avg_score_by_algo")


# =============================================================================
# Graphe 2 : Score maximum par algorithme
# =============================================================================

def graph_max_score_by_algo(rows: List[sqlite3.Row]):
    print("[2/7] Score maximum par algorithme...")
    algos = fetch_algos_present()
    if not algos:
        return

    maxs = []
    for algo in algos:
        scores = [r["score"] for r in rows if r["algo"] == algo]
        maxs.append(max(scores) if scores else 0)

    fig, ax = plt.subplots(figsize=(7, 5))
    fig.patch.set_facecolor("#FAFAFA")
    ax.set_facecolor("#FAFAFA")

    colors = [algo_color(a) for a in algos]
    bars = ax.bar(algos, maxs, color=colors, width=0.5, zorder=3)
    _bar_label(ax, bars, fmt="{:.0f}")

    ax.set_title("Score maximum par algorithme", fontsize=14, fontweight="bold", pad=12)
    ax.set_ylabel("Score max")
    ax.set_xlabel("Algorithme")
    ax.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))

    save_fig(fig, "02_max_score_by_algo")


# =============================================================================
# Graphe 3 : Taux de succès (score > 0) par algorithme
# =============================================================================

def graph_success_rate(rows: List[sqlite3.Row]):
    print("[3/7] Taux de succès par algorithme...")
    algos = fetch_algos_present()
    if not algos:
        return

    rates = []
    for algo in algos:
        subset = [r for r in rows if r["algo"] == algo]
        if not subset:
            rates.append(0)
            continue
        successes = sum(1 for r in subset if (r["score"] or 0) > 0)
        rates.append(successes / len(subset) * 100)

    fig, ax = plt.subplots(figsize=(7, 5))
    fig.patch.set_facecolor("#FAFAFA")
    ax.set_facecolor("#FAFAFA")

    colors = [algo_color(a) for a in algos]
    bars = ax.bar(algos, rates, color=colors, width=0.5, zorder=3)
    _bar_label(ax, bars, fmt="{:.1f}%")

    ax.set_title("Taux de succès par algorithme\n(parties avec score > 0)", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Taux de succès (%)")
    ax.set_xlabel("Algorithme")
    ax.set_ylim(0, 110)
    ax.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax.axhline(100, color="#CCCCCC", linestyle=":", linewidth=1)

    save_fig(fig, "03_success_rate")


# =============================================================================
# Graphe 4 : Nombre moyen d'étapes par algorithme
# =============================================================================

def graph_avg_steps(rows: List[sqlite3.Row]):
    print("[4/7] Nombre moyen d'étapes par algorithme...")
    algos = fetch_algos_present()
    if not algos:
        return

    avgs = []
    for algo in algos:
        steps = [r["steps"] for r in rows if r["algo"] == algo and r["steps"] is not None]
        avgs.append(np.mean(steps) if steps else 0)

    fig, ax = plt.subplots(figsize=(7, 5))
    fig.patch.set_facecolor("#FAFAFA")
    ax.set_facecolor("#FAFAFA")

    colors = [algo_color(a) for a in algos]
    bars = ax.bar(algos, avgs, color=colors, width=0.5, zorder=3)
    _bar_label(ax, bars)

    ax.set_title("Nombre moyen d'étapes par algorithme", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Étapes moyennes")
    ax.set_xlabel("Algorithme")
    ax.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)

    save_fig(fig, "04_avg_steps")



# =============================================================================
# Graphe 6 : Évolution du score dans le temps (par algorithme)
# =============================================================================

def graph_score_over_time(rows: List[sqlite3.Row]):
    print("[5/7] Évolution du score au fil des parties...")
    algos = fetch_algos_present()
    if not algos:
        return

    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor("#FAFAFA")
    ax.set_facecolor("#FAFAFA")

    plotted = False
    for algo in algos:
        subset = [(r["id"], r["score"]) for r in rows if r["algo"] == algo]
        if not subset:
            continue
        ids, scores = zip(*subset)
        color = algo_color(algo)
        ax.plot(ids, scores, marker="o", markersize=4, linewidth=1.5,
                color=color, alpha=0.85, label=algo)
        # Moyenne mobile sur 5 parties
        if len(scores) >= 5:
            window = np.convolve(scores, np.ones(5) / 5, mode="valid")
            ax.plot(ids[4:], window, linewidth=2.5, linestyle="--", color=color, alpha=0.5)
        plotted = True

    if not plotted:
        print("  [SKIP] Aucune donnée disponible.")
        plt.close(fig)
        return

    ax.set_title("Évolution du score par partie", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("ID de la partie")
    ax.set_ylabel("Score")
    ax.legend(title="Algorithme", framealpha=0.5)
    ax.grid(linestyle="--", alpha=0.3)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))

    # Petite note sur la moyenne mobile
    ax.annotate("-- Moyenne mobile (5 parties)", xy=(0.01, 0.97),
                xycoords="axes fraction", fontsize=7, color="#888888", va="top")

    save_fig(fig, "06_score_over_time")


# =============================================================================
# Graphe 7 : Comparaison par type de grille
# =============================================================================

def graph_score_by_grid(rows: List[sqlite3.Row]):
    print("[6/7] Score moyen par algorithme et type de grille...")
    algos = fetch_algos_present()
    grids = fetch_grid_types()

    if not algos or not grids:
        print("  [SKIP] Données insuffisantes.")
        return

    # Matrice scores moyens : algo x grid
    matrix = {}
    for algo in algos:
        matrix[algo] = {}
        for grid in grids:
            subset = [r["score"] for r in rows if r["algo"] == algo and r["grid_type"] == grid]
            matrix[algo][grid] = np.mean(subset) if subset else 0

    x = np.arange(len(grids))
    width = 0.7 / max(len(algos), 1)

    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor("#FAFAFA")
    ax.set_facecolor("#FAFAFA")

    for i, algo in enumerate(algos):
        vals = [matrix[algo][g] for g in grids]
        offset = (i - len(algos) / 2 + 0.5) * width
        bars = ax.bar(x + offset, vals, width=width * 0.9,
                      color=algo_color(algo), label=algo, zorder=3)

    ax.set_title("Score moyen par algorithme et type de grille", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Type de grille")
    ax.set_ylabel("Score moyen")
    ax.set_xticks(x)
    ax.set_xticklabels(grids)
    ax.legend(title="Algorithme", framealpha=0.5)
    ax.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)

    save_fig(fig, "07_score_by_grid")


# =============================================================================
# Graphe 8 : Tableau de bord récapitulatif (dashboard)
# =============================================================================

def graph_dashboard(rows: List[sqlite3.Row]):
    print("[7/7] Tableau de bord récapitulatif...")
    algos = fetch_algos_present()
    if not algos:
        return

    fig = plt.figure(figsize=(14, 9))
    fig.patch.set_facecolor("#F4F6F9")
    fig.suptitle("Snake Game — Tableau de bord comparatif",
                 fontsize=17, fontweight="bold", y=0.98, color="#222222")

    gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.45, wspace=0.35)

    # --- A : Score moyen ---
    ax_avg = fig.add_subplot(gs[0, 0])
    avgs = [np.mean([r["score"] for r in rows if r["algo"] == a] or [0]) for a in algos]
    bars = ax_avg.bar(algos, avgs, color=[algo_color(a) for a in algos], width=0.5, zorder=3)
    _bar_label(ax_avg, bars)
    ax_avg.set_title("Score moyen", fontweight="bold")
    ax_avg.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax_avg.set_facecolor("#F4F6F9")

    # --- B : Score max ---
    ax_max = fig.add_subplot(gs[0, 1])
    maxs = [max([r["score"] for r in rows if r["algo"] == a] or [0]) for a in algos]
    bars = ax_max.bar(algos, maxs, color=[algo_color(a) for a in algos], width=0.5, zorder=3)
    _bar_label(ax_max, bars, fmt="{:.0f}")
    ax_max.set_title("Score maximum", fontweight="bold")
    ax_max.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax_max.set_facecolor("#F4F6F9")

    # --- C : Taux de succès ---
    ax_rate = fig.add_subplot(gs[0, 2])
    rates = []
    for algo in algos:
        subset = [r for r in rows if r["algo"] == algo]
        if subset:
            rates.append(sum(1 for r in subset if (r["score"] or 0) > 0) / len(subset) * 100)
        else:
            rates.append(0)
    wedges, texts, autotexts = ax_rate.pie(
        rates, labels=algos,
        colors=[algo_color(a) for a in algos],
        autopct="%1.1f%%", startangle=90,
        wedgeprops=dict(edgecolor="white", linewidth=1.5)
    )
    for at in autotexts:
        at.set_fontsize(8)
    ax_rate.set_title("Répartition des succès", fontweight="bold")

    # --- D : Étapes moyennes ---
    ax_steps = fig.add_subplot(gs[1, 0])
    avg_steps = [np.mean([r["steps"] for r in rows if r["algo"] == a and r["steps"] is not None] or [0]) for a in algos]
    bars = ax_steps.bar(algos, avg_steps, color=[algo_color(a) for a in algos], width=0.5, zorder=3)
    _bar_label(ax_steps, bars)
    ax_steps.set_title("Étapes moyennes", fontweight="bold")
    ax_steps.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax_steps.set_facecolor("#F4F6F9")

    # --- E : Durée moyenne (secondes) ---
    ax_time = fig.add_subplot(gs[1, 1])
    avg_times = [np.mean([(r["duration_ms"] or 0) / 1000 for r in rows if r["algo"] == a] or [0]) for a in algos]
    bars = ax_time.bar(algos, avg_times, color=[algo_color(a) for a in algos], width=0.5, zorder=3)
    _bar_label(ax_time, bars, fmt="{:.2f}s")
    ax_time.set_title("Durée moyenne (s)", fontweight="bold")
    ax_time.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax_time.set_facecolor("#F4F6F9")

    # --- F : Nombre de parties ---
    ax_count = fig.add_subplot(gs[1, 2])
    counts = [len([r for r in rows if r["algo"] == a]) for a in algos]
    bars = ax_count.bar(algos, counts, color=[algo_color(a) for a in algos], width=0.5, zorder=3)
    _bar_label(ax_count, bars, fmt="{:.0f}")
    ax_count.set_title("Nombre de parties", fontweight="bold")
    ax_count.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax_count.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax_count.set_facecolor("#F4F6F9")

    # Légende globale
    patches = [mpatches.Patch(color=algo_color(a), label=a) for a in algos]
    fig.legend(handles=patches, loc="lower center", ncol=len(algos),
               framealpha=0.6, fontsize=10, title="Algorithme",
               bbox_to_anchor=(0.5, -0.01))

    # Timestamp
    ts = datetime.now().strftime("%d/%m/%Y %H:%M")
    fig.text(0.99, 0.01, f"Généré le {ts}", ha="right", va="bottom",
             fontsize=7, color="#AAAAAA")

    save_fig(fig, "08_dashboard")


# =============================================================================
# Point d'entrée
# =============================================================================

def main():
    print("=" * 55)
    print("  Snake Game — Générateur de graphes comparatifs")
    print("=" * 55)

    if not check_db():
        return

    rows = fetch_all()

    graph_avg_score_by_algo(rows)
    graph_max_score_by_algo(rows)
    graph_success_rate(rows)
    graph_avg_steps(rows)
    graph_score_over_time(rows)
    graph_score_by_grid(rows)
    graph_dashboard(rows)

    print(f"\n✓ Tous les graphes ont été générés dans : ./{OUTPUT_DIR}/")
    print("=" * 55)


if __name__ == "__main__":
    main()