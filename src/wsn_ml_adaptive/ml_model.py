from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

FEATURE_COLS = [
    "event_strength",
    "queue_ratio",
    "loss_prob",
    "delay_ms",
    "residual_energy_ratio",
]

TARGET_COL = "oracle_interval"


def oracle_interval(
    event_strength: float,
    queue_ratio: float,
    loss_prob: float,
    residual_energy_ratio: float,
    min_interval: int,
    max_interval: int,
) -> int:
    raw = (
        max_interval
        - 7.0 * event_strength
        + 9.0 * queue_ratio
        + 8.0 * loss_prob
        + 3.0 * (1.0 - residual_energy_ratio)
    )
    return int(np.clip(np.rint(raw), min_interval, max_interval))


def make_training_frame(
    n_rows: int,
    min_interval: int,
    max_interval: int,
    seed: int = 42,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    frame = pd.DataFrame(
        {
            "event_strength": rng.uniform(0.0, 1.0, size=n_rows),
            "queue_ratio": rng.uniform(0.0, 1.0, size=n_rows),
            "loss_prob": rng.uniform(0.0, 0.6, size=n_rows),
            "delay_ms": rng.uniform(8.0, 140.0, size=n_rows),
            "residual_energy_ratio": rng.uniform(0.2, 1.0, size=n_rows),
        }
    )

    frame[TARGET_COL] = frame.apply(
        lambda r: oracle_interval(
            event_strength=float(r["event_strength"]),
            queue_ratio=float(r["queue_ratio"]),
            loss_prob=float(r["loss_prob"]),
            residual_energy_ratio=float(r["residual_energy_ratio"]),
            min_interval=min_interval,
            max_interval=max_interval,
        ),
        axis=1,
    )
    frame[TARGET_COL] = np.clip(
        frame[TARGET_COL] + rng.normal(0, 0.8, size=n_rows), min_interval, max_interval
    ).round()
    return frame


def train_model(
    training_df: pd.DataFrame,
    model_out: Path,
) -> dict[str, float]:
    x = training_df[FEATURE_COLS]
    y = training_df[TARGET_COL]

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=220,
        max_depth=10,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(x_train, y_train)
    preds = model.predict(x_test)

    metrics = {
        "mae": float(mean_absolute_error(y_test, preds)),
        "r2": float(r2_score(y_test, preds)),
    }

    model_out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_out)
    return metrics


def load_model(path: Path):
    return joblib.load(path)


def predict_interval(model, features: dict[str, float], min_interval: int, max_interval: int) -> int:
    row = pd.DataFrame([features])[FEATURE_COLS]
    pred = float(model.predict(row)[0])
    return int(np.clip(np.rint(pred), min_interval, max_interval))
