#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from wsn_ml_adaptive.ml_model import make_training_frame, train_model


def main() -> None:
    parser = argparse.ArgumentParser(description="Train adaptive interval ML model")
    parser.add_argument(
        "--input-csv",
        type=Path,
        default=None,
        help="Optional training CSV with feature columns + oracle_interval",
    )
    args = parser.parse_args()

    processed_dir = Path("data/processed")
    model_path = Path("outputs/models/adaptive_interval_model.joblib")

    if args.input_csv is not None:
        train_df = pd.read_csv(args.input_csv)
    else:
        train_df = make_training_frame(
            n_rows=12000,
            min_interval=4,
            max_interval=20,
            seed=42,
        )

    processed_dir.mkdir(parents=True, exist_ok=True)
    train_df.to_csv(processed_dir / "training_data.csv", index=False)

    metrics = train_model(train_df, model_out=model_path)
    Path("outputs").mkdir(parents=True, exist_ok=True)
    Path("outputs/model_metrics.txt").write_text(
        f"mae: {metrics['mae']}\n"
        f"r2: {metrics['r2']}\n",
        encoding="utf-8",
    )

    print("Model trained")
    print(f"MAE: {metrics['mae']:.4f}")
    print(f"R2 : {metrics['r2']:.4f}")
    print(f"Saved model: {model_path}")


if __name__ == "__main__":
    main()
