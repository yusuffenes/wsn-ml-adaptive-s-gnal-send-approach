from dataclasses import dataclass


@dataclass(frozen=True)
class SimulationConfig:
    duration_steps: int = 3600
    n_nodes: int = 30
    random_seed: int = 42


@dataclass(frozen=True)
class StrategyConfig:
    periodic_interval: int = 10
    event_threshold: float = 1.2
    min_interval: int = 4
    max_interval: int = 20


@dataclass(frozen=True)
class EnergyModel:
    tx_cost: float = 0.45
    rx_cost: float = 0.08
    idle_cost: float = 0.015
    collision_cost: float = 0.11


@dataclass(frozen=True)
class NetworkModel:
    base_loss: float = 0.02
    queue_capacity: int = 45
    service_rate: float = 2.3
    congestion_factor: float = 0.055
    base_delay_ms: float = 11.0
