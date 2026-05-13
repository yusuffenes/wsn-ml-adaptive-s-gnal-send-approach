from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd

from .config import EnergyModel, NetworkModel, SimulationConfig, StrategyConfig
from .ml_model import oracle_interval, predict_interval


def generate_environment(duration_steps: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    time = np.arange(duration_steps)
    baseline = 2.4 + 0.05 * np.sin(2 * np.pi * time / 720)
    slow_drift = 0.08 * np.sin(2 * np.pi * time / 320)
    noise = rng.normal(0.0, 0.03, size=duration_steps)
    value = baseline + slow_drift + noise

    burst_count = max(4, duration_steps // 420)
    centers = rng.choice(duration_steps, size=burst_count, replace=False)
    widths = rng.integers(6, 20, size=burst_count)
    amplitudes = rng.uniform(0.35, 0.85, size=burst_count)
    for center, width, amp in zip(centers, widths, amplitudes):
        idx = np.arange(duration_steps)
        value += amp * np.exp(-((idx - center) ** 2) / (2.0 * (width ** 2)))

    delta = np.abs(np.diff(value, prepend=value[0]))
    event_strength = np.clip(delta / np.percentile(delta, 92), 0.0, 1.0)

    return pd.DataFrame(
        {
            "step": time,
            "vibration_g": value,
            "event_strength": event_strength,
        }
    )


def _network_step(
    tx_attempts: int,
    queue_level: float,
    cfg_network: NetworkModel,
    cfg_energy: EnergyModel,
    n_nodes: int,
    rng: np.random.Generator,
) -> dict[str, float]:
    queue_after_arrival = max(0.0, queue_level + tx_attempts)
    queue_after_service = max(0.0, queue_after_arrival - cfg_network.service_rate)
    queue_after_service += max(0.0, rng.normal(0, 0.6))
    queue_ratio = min(queue_after_service / cfg_network.queue_capacity, 1.0)

    loss_prob = min(
        cfg_network.base_loss + cfg_network.congestion_factor * queue_after_service,
        0.9,
    )

    delivered = int(rng.binomial(tx_attempts, max(0.0, 1.0 - loss_prob)))
    dropped = tx_attempts - delivered

    delay_ms = (
        cfg_network.base_delay_ms * (1.0 + 3.2 * queue_ratio) + rng.uniform(0.2, 3.4)
    )

    energy = (
        tx_attempts * cfg_energy.tx_cost
        + delivered * cfg_energy.rx_cost
        + (n_nodes - min(tx_attempts, n_nodes)) * cfg_energy.idle_cost
        + dropped * cfg_energy.collision_cost
    )

    return {
        "queue_level": queue_after_service,
        "queue_ratio": queue_ratio,
        "loss_prob": loss_prob,
        "delivered_packets": delivered,
        "dropped_packets": dropped,
        "delay_ms": delay_ms,
        "energy_mj": energy,
    }


def simulate(
    strategy: str,
    env_df: pd.DataFrame,
    sim_cfg: SimulationConfig,
    strat_cfg: StrategyConfig,
    model=None,
) -> pd.DataFrame:
    rng = np.random.default_rng(sim_cfg.random_seed + hash(strategy) % 1000)
    net_cfg = NetworkModel()
    energy_cfg = EnergyModel()

    rows: list[dict[str, float]] = []

    queue_level = 0.0
    residual_energy = sim_cfg.n_nodes * 5000.0
    current_interval = strat_cfg.periodic_interval
    next_tx_step = rng.integers(0, strat_cfg.periodic_interval, size=sim_cfg.n_nodes)

    for _, item in env_df.iterrows():
        step = int(item["step"])
        event_strength = float(item["event_strength"])

        if strategy == "periodic":
            current_interval = strat_cfg.periodic_interval
            due = next_tx_step <= step
            tx_attempts = int(np.sum(due))
            # Per-node asynchronous periodic reporting (closer to real deployments).
            next_tx_step[due] = step + current_interval + rng.integers(0, 2, size=tx_attempts)

        elif strategy == "event_driven":
            event_probability = min(0.03 + 0.8 * event_strength, 0.95)
            tx_attempts = int(rng.binomial(sim_cfg.n_nodes, event_probability))
            current_interval = 1

        elif strategy == "adaptive_ml":
            if model is None:
                raise ValueError("adaptive_ml strategy requires a trained model")

            features = {
                "event_strength": event_strength,
                "queue_ratio": min(queue_level / NetworkModel().queue_capacity, 1.0),
                "loss_prob": min(net_cfg.base_loss + net_cfg.congestion_factor * queue_level, 0.9),
                "delay_ms": net_cfg.base_delay_ms * (1.0 + 3.2 * min(queue_level / net_cfg.queue_capacity, 1.0)),
                "residual_energy_ratio": max(
                    0.0,
                    min(residual_energy / (sim_cfg.n_nodes * 5000.0), 1.0),
                ),
            }
            current_interval = predict_interval(
                model=model,
                features=features,
                min_interval=strat_cfg.min_interval,
                max_interval=strat_cfg.max_interval,
            )
            due = next_tx_step <= step
            tx_attempts = int(np.sum(due))
            # Apply adaptive interval to next schedule of nodes that just transmitted.
            next_tx_step[due] = step + current_interval + rng.integers(0, 2, size=tx_attempts)

        else:
            raise ValueError(f"Unknown strategy: {strategy}")

        step_result = _network_step(
            tx_attempts=tx_attempts,
            queue_level=queue_level,
            cfg_network=net_cfg,
            cfg_energy=energy_cfg,
            n_nodes=sim_cfg.n_nodes,
            rng=rng,
        )

        queue_level = float(step_result["queue_level"])
        residual_energy = max(0.0, residual_energy - float(step_result["energy_mj"]))

        oracle = oracle_interval(
            event_strength=event_strength,
            queue_ratio=float(step_result["queue_ratio"]),
            loss_prob=float(step_result["loss_prob"]),
            residual_energy_ratio=max(
                0.0,
                min(residual_energy / (sim_cfg.n_nodes * 5000.0), 1.0),
            ),
            min_interval=strat_cfg.min_interval,
            max_interval=strat_cfg.max_interval,
        )

        rows.append(
            {
                "step": step,
                "strategy": strategy,
                "event_strength": event_strength,
                "tx_attempts": tx_attempts,
                "interval": current_interval,
                "oracle_interval": oracle,
                **step_result,
                "residual_energy_mj": residual_energy,
                "residual_energy_ratio": max(
                    0.0,
                    min(residual_energy / (sim_cfg.n_nodes * 5000.0), 1.0),
                ),
            }
        )

    return pd.DataFrame(rows)


def run_experiment(model=None) -> dict[str, pd.DataFrame]:
    sim_cfg = SimulationConfig()
    strat_cfg = StrategyConfig()
    env = generate_environment(duration_steps=sim_cfg.duration_steps, seed=sim_cfg.random_seed)

    periodic = simulate(
        strategy="periodic",
        env_df=env,
        sim_cfg=sim_cfg,
        strat_cfg=strat_cfg,
    )
    event_driven = simulate(
        strategy="event_driven",
        env_df=env,
        sim_cfg=sim_cfg,
        strat_cfg=strat_cfg,
    )

    adaptive = simulate(
        strategy="adaptive_ml",
        env_df=env,
        sim_cfg=sim_cfg,
        strat_cfg=strat_cfg,
        model=model,
    )

    return {
        "env": env,
        "periodic": periodic,
        "event_driven": event_driven,
        "adaptive_ml": adaptive,
        "sim_config": pd.DataFrame([asdict(sim_cfg)]),
        "strategy_config": pd.DataFrame([asdict(strat_cfg)]),
    }


def save_results(result_map: dict[str, pd.DataFrame], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, df in result_map.items():
        if isinstance(df, pd.DataFrame):
            df.to_csv(output_dir / f"{name}.csv", index=False)
