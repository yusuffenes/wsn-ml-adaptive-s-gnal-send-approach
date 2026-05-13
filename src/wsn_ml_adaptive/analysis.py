from __future__ import annotations

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

matplotlib.use("Agg")

plt.style.use("seaborn-v0_8-whitegrid")


def summarize_metrics(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for name in ["periodic", "event_driven", "adaptive_ml"]:
        df = frames[name]
        total_tx = float(df["tx_attempts"].sum())
        total_delivered = float(df["delivered_packets"].sum())
        total_energy = float(df["energy_mj"].sum())

        pdr = (100.0 * total_delivered / total_tx) if total_tx > 0 else 0.0

        rows.append(
            {
                "strategy": name,
                "total_tx_packets": total_tx,
                "total_delivered_packets": total_delivered,
                "pdr_percent": pdr,
                "mean_delay_ms": float(df["delay_ms"].mean()),
                "total_energy_mj": total_energy,
                "energy_per_delivered_mj": (
                    total_energy / total_delivered if total_delivered > 0 else float("nan")
                ),
                "final_residual_energy_mj": float(df["residual_energy_mj"].iloc[-1]),
                "mean_interval": float(df["interval"].mean()),
            }
        )

    summary = pd.DataFrame(rows).sort_values("total_energy_mj")
    return summary


def make_plots(frames: dict[str, pd.DataFrame], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    merged = pd.concat(
        [frames["periodic"], frames["event_driven"], frames["adaptive_ml"]],
        ignore_index=True,
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    for strategy, g in merged.groupby("strategy"):
        ax.plot(g["step"], g["energy_mj"].cumsum(), label=strategy)
    ax.set_title("Cumulative Energy Consumption (Machine Vibration)")
    ax.set_xlabel("Step")
    ax.set_ylabel("Energy (mJ)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "cumulative_energy.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    for strategy, g in merged.groupby("strategy"):
        roll = g["delay_ms"].rolling(window=50, min_periods=1).mean()
        ax.plot(g["step"], roll, label=strategy)
    ax.set_title("Rolling Delay (50-step avg, Vibration Monitoring)")
    ax.set_xlabel("Step")
    ax.set_ylabel("Delay (ms)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "delay_trend.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    adaptive = frames["adaptive_ml"]
    ax.plot(adaptive["step"], adaptive["interval"], color="#1f77b4", label="predicted interval")
    ax.plot(adaptive["step"], adaptive["oracle_interval"], color="#ff7f0e", alpha=0.55, label="oracle interval")
    ax.set_title("Adaptive Sampling Interval (Vibration Monitoring)")
    ax.set_xlabel("Step")
    ax.set_ylabel("Interval (steps)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "adaptive_interval.png", dpi=140)
    plt.close(fig)


def make_markdown_report(summary_df: pd.DataFrame, model_metrics: dict[str, float], out_path: Path) -> None:
    best = summary_df.sort_values("total_energy_mj").iloc[0]
    try:
        comparison_table = summary_df.to_markdown(index=False)
    except Exception:
        comparison_table = summary_df.to_string(index=False)

    lines = [
        "# Experiment Summary (Machine Vibration Monitoring)",
        "",
        "## ML Model Quality",
        f"- MAE: {model_metrics['mae']:.3f}",
        f"- R2: {model_metrics['r2']:.3f}",
        "",
        "## Strategy Comparison",
        "",
        comparison_table,
        "",
        "## Key Result",
        f"- Lowest total energy: **{best['strategy']}** ({best['total_energy_mj']:.2f} mJ)",
    ]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
