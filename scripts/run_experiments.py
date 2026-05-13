#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
from datetime import datetime

from wsn_ml_adaptive.analysis import make_markdown_report, make_plots, summarize_metrics
from wsn_ml_adaptive.ml_model import load_model
from wsn_ml_adaptive.simulation import run_experiment, save_results


def main() -> None:
    model_path = Path("outputs/models/adaptive_interval_model.joblib")
    if not model_path.exists():
        raise SystemExit(
            "Model not found. Run `uv run python scripts/train_model.py` first."
        )

    print("Loading model...")
    model = load_model(model_path)

    print("Running simulations...")
    result = run_experiment(model=model)
    print("Saving CSV outputs...")
    save_results(result, output_dir=Path("outputs/csv"))

    print("Computing summary metrics...")
    summary_df = summarize_metrics(result)
    summary_path = Path("outputs/summary_metrics.csv")
    try:
        summary_df.to_csv(summary_path, index=False)
    except PermissionError:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary_path = Path(f"outputs/summary_metrics_{ts}.csv")
        summary_df.to_csv(summary_path, index=False)
        print(f"Warning: default summary file is locked, wrote {summary_path} instead.")

    print("Generating plots...")
    make_plots(result, out_dir=Path("outputs/plots"))

    model_metrics = {
        "mae": float("nan"),
        "r2": float("nan"),
    }

    metrics_file = Path("outputs/model_metrics.txt")
    if metrics_file.exists():
        values = {}
        for line in metrics_file.read_text(encoding="utf-8").splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                values[k.strip().lower()] = float(v.strip())
        if "mae" in values:
            model_metrics["mae"] = values["mae"]
        if "r2" in values:
            model_metrics["r2"] = values["r2"]

    print("Writing report...")
    report_path = Path("outputs/REPORT.md")
    try:
        make_markdown_report(summary_df, model_metrics, out_path=report_path)
    except PermissionError:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = Path(f"outputs/REPORT_{ts}.md")
        make_markdown_report(summary_df, model_metrics, out_path=report_path)
        print(f"Warning: default report file is locked, wrote {report_path} instead.")

    print("Experiment completed.")
    print(f"Summary file: {summary_path}")
    print(f"Report file : {report_path}")
    print(summary_df.to_string(index=False))


if __name__ == "__main__":
    main()
