#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

SYNTHETIC_PATTERN = re.compile(
    r"time=(?P<time>\d+)\s+node=(?P<node>\d+)\s+event=(?P<event>\w+)\s+"
    r"queue=(?P<queue>[0-9.]+)\s+loss=(?P<loss>[0-9.]+)\s+delay=(?P<delay>[0-9.]+)\s+energy=(?P<energy>[0-9.]+)"
)

COOJA_PATTERN = re.compile(
    r"(?P<time>\d{2}:\d{2}\.\d{3})\s+ID:(?P<node>\d+)\s+\[INFO:\s*App\s*\]\s+(?P<msg>.+)$"
)

SEND_REQ_PATTERN = re.compile(r"Sending request\s+(?P<seq>\d+)\s+to")
RECV_RESP_PATTERN = re.compile(r"Received response\s+'hello\s+(?P<seq>\d+)'\s+from")
TXRX_PATTERN = re.compile(r"Tx/Rx/MissedTx:\s*(?P<tx>\d+)\s*/\s*(?P<rx>\d+)\s*/\s*(?P<miss>\d+)")


def _mmss_to_ms(time_str: str) -> int:
    mm, rest = time_str.split(":")
    ss, mmm = rest.split(".")
    return int(mm) * 60_000 + int(ss) * 1000 + int(mmm)


def parse_synthetic_log(path: Path) -> pd.DataFrame:
    rows = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = SYNTHETIC_PATTERN.search(line)
        if not m:
            continue
        rows.append(
            {
                "step": int(m.group("time")),
                "node": int(m.group("node")),
                "event": m.group("event"),
                "queue_ratio": float(m.group("queue")),
                "loss_prob": float(m.group("loss")),
                "delay_ms": float(m.group("delay")),
                "energy_mj": float(m.group("energy")),
            }
        )
    return pd.DataFrame(rows)


def parse_cooja_log(path: Path) -> pd.DataFrame:
    rows = []
    pending_send: dict[tuple[int, int], int] = {}
    counters: dict[int, dict[str, int]] = {}
    last_delay: dict[int, float] = {}
    energy: dict[int, float] = {}

    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = COOJA_PATTERN.search(line)
        if not m:
            continue

        step_ms = _mmss_to_ms(m.group("time"))
        node = int(m.group("node"))
        msg = m.group("msg")

        if node not in counters:
            counters[node] = {"tx": 0, "rx": 0, "miss": 0}
            last_delay[node] = 0.0
            energy[node] = 0.0

        event = "other"
        tx_delta = 0
        rx_delta = 0
        miss_delta = 0
        delay_ms = last_delay[node]

        send_m = SEND_REQ_PATTERN.search(msg)
        recv_m = RECV_RESP_PATTERN.search(msg)
        txrx_m = TXRX_PATTERN.search(msg)

        if send_m:
            event = "tx_request"
            tx_delta = 1
            seq = int(send_m.group("seq"))
            pending_send[(node, seq)] = step_ms
        elif recv_m:
            event = "rx_response"
            rx_delta = 1
            seq = int(recv_m.group("seq"))
            start = pending_send.pop((node, seq), None)
            if start is not None:
                delay_ms = float(max(0, step_ms - start))
                last_delay[node] = delay_ms
        elif "Received request" in msg:
            event = "rx_request"
            rx_delta = 1
        elif "Sending response" in msg:
            event = "tx_response"
            tx_delta = 1
        elif txrx_m:
            event = "txrx_stats"
            tx_total = int(txrx_m.group("tx"))
            rx_total = int(txrx_m.group("rx"))
            miss_total = int(txrx_m.group("miss"))
            tx_delta = max(0, tx_total - counters[node]["tx"])
            rx_delta = max(0, rx_total - counters[node]["rx"])
            miss_delta = max(0, miss_total - counters[node]["miss"])

        counters[node]["tx"] += tx_delta
        counters[node]["rx"] += rx_delta
        counters[node]["miss"] += miss_delta

        attempts = counters[node]["tx"] + counters[node]["miss"]
        loss_prob = counters[node]["miss"] / attempts if attempts > 0 else 0.0
        queue_ratio = min(1.0, loss_prob * 1.4)

        # Coarse energy proxy for comparison when Energest is not logged.
        energy[node] += tx_delta * 0.45 + rx_delta * 0.08 + miss_delta * 0.11 + 0.015

        rows.append(
            {
                "step": step_ms,
                "node": node,
                "event": event,
                "queue_ratio": float(queue_ratio),
                "loss_prob": float(loss_prob),
                "delay_ms": float(delay_ms),
                "energy_mj": float(energy[node]),
            }
        )

    return pd.DataFrame(rows)


def parse_log(path: Path) -> pd.DataFrame:
    synthetic_df = parse_synthetic_log(path)
    if not synthetic_df.empty:
        return synthetic_df

    cooja_df = parse_cooja_log(path)
    if not cooja_df.empty:
        return cooja_df

    raise ValueError(
        "No matching lines found for supported formats (synthetic or Cooja App log)."
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Parse Contiki/Cooja logs to a CSV format for ML analysis"
    )
    parser.add_argument("input", type=Path, help="Raw Cooja log file")
    parser.add_argument("--output", type=Path, default=Path("data/raw/contiki_logs.csv"))
    args = parser.parse_args()

    df = parse_log(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False)
    print(f"Parsed {len(df)} rows -> {args.output}")


if __name__ == "__main__":
    main()
