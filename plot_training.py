import os
import csv
import matplotlib.pyplot as plt


CSV_PATH = "logs/rl_train.csv"
OUT_DIR = "plots"


def read_csv(path):
    episodes = []
    scores = []
    total_rewards = []
    steps = []
    epsilons = []
    avg100 = []
    q_states = []

    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            episodes.append(int(row["episode"]))
            scores.append(float(row["score"]))
            total_rewards.append(float(row["total_reward"]))
            steps.append(float(row["steps"]))
            epsilons.append(float(row["epsilon"]))
            avg100.append(float(row["avg_score_100"]))
            q_states.append(float(row["q_states"]))

    return episodes, scores, total_rewards, steps, epsilons, avg100, q_states


def save_plot(fig, filename):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, filename)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    print(f"✅ Saved: {path}")


def plot_line(x, y, title, xlabel, ylabel, filename):
    fig = plt.figure()
    plt.plot(x, y)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.grid(True, alpha=0.25)
    save_plot(fig, filename)
    plt.close(fig)


def main():
    if not os.path.exists(CSV_PATH):
        print(f"❌ CSV introuvable: {CSV_PATH}")
        print("Lance d'abord: python train_rl.py")
        return

    x, score, total_reward, steps, eps, avg100, q_states = read_csv(CSV_PATH)

    plot_line(
        x, score,
        "RL Training - Score par episode",
        "Episode", "Score",
        "01_score_per_episode.png"
    )

    plot_line(
        x, avg100,
        "RL Training - Moyenne glissante (100 episodes)",
        "Episode", "Avg Score (100)",
        "02_avg100_score.png"
    )

    plot_line(
        x, total_reward,
        "RL Training - Reward total par episode",
        "Episode", "Total Reward",
        "03_total_reward.png"
    )

    plot_line(
        x, eps,
        "RL Training - Epsilon (exploration) par episode",
        "Episode", "Epsilon",
        "04_epsilon.png"
    )

    plot_line(
        x, steps,
        "RL Training - Steps par episode",
        "Episode", "Steps",
        "05_steps.png"
    )

    plot_line(
        x, q_states,
        "RL Training - Nombre d'etats dans la Q-table",
        "Episode", "Q States",
        "06_q_states.png"
    )

    print("\n📌 Graphes générés dans le dossier: plots/")


if __name__ == "__main__":
    main()
