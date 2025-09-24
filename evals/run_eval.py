import argparse
from pathlib import Path

from market.simulator.exec_policy import train_short

BASE = Path(__file__).resolve().parents[1]


def main(episodes: int, steps_per_episode: int, seed: int) -> None:
    train_short(episodes=episodes, steps_per_episode=steps_per_episode, seed=seed)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodes", type=int, default=5)
    ap.add_argument("--steps-per-episode", type=int, default=128)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    main(args.episodes, args.steps_per_episode, args.seed)
