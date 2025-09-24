from __future__ import annotations

try:
    from ray.rllib.algorithms.ppo import PPO
except Exception:  # pragma: no cover - fallback if ray not present
    PPO = None

from .env import MarketEnv


def train_short(
    episodes: int = 5, steps_per_episode: int = 128, seed: int = 42
) -> None:
    """Runs a short RL training or a random policy fallback if RLlib unavailable."""
    if PPO is None:
        # Fallback: run random episodes
        env = MarketEnv()
        for _ in range(episodes):
            obs, _ = env.reset(seed=seed)
            done = False
            steps = 0
            while not done and steps < steps_per_episode:
                action = env.action_space.sample()
                obs, reward, done, truncated, info = env.step(action)
                steps += 1
        return

    # Minimal RLlib config
    import ray

    if not ray.is_initialized():
        ray.init(ignore_reinit_error=True, include_dashboard=False, num_cpus=1)

    config = {
        "env": MarketEnv,
        "framework": "torch",
        "num_workers": 0,
        "train_batch_size": max(steps_per_episode, 128),
        "rollout_fragment_length": 32,
        "sgd_minibatch_size": 32,
        "num_sgd_iter": 2,
        "lr": 2e-4,
    }

    algo = PPO(config=config)
    for _ in range(episodes):
        algo.train()
