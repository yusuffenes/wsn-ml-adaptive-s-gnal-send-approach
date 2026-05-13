#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
import xml.etree.ElementTree as ET


def _text(elem: ET.Element | None, default: str = "") -> str:
    if elem is None or elem.text is None:
        return default
    return elem.text.strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a realistic Cooja .csc from rpl-udp base")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path.home() / "contiki-ng/examples/rpl-udp/rpl-udp-cooja.csc",
        help="Base .csc file",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("cooja/wsn_realistic_1server_8clients.csc"),
        help="Output .csc file",
    )
    parser.add_argument("--clients", type=int, default=8, help="Number of client motes")
    parser.add_argument("--tx-success", type=float, default=0.94)
    parser.add_argument("--rx-success", type=float, default=0.90)
    parser.add_argument("--tx-range", type=float, default=42.0)
    parser.add_argument("--int-range", type=float, default=85.0)
    args = parser.parse_args()

    tree = ET.parse(args.input)
    root = tree.getroot()
    sim = root.find("simulation")
    if sim is None:
        raise SystemExit("Invalid .csc: <simulation> section not found")

    title = sim.find("title")
    if title is not None:
        title.text = "WSN Realistic: 1 Server + {} Clients".format(args.clients)

    radio = sim.find("radiomedium")
    if radio is not None:
        txr = radio.find("transmitting_range")
        intr = radio.find("interference_range")
        stx = radio.find("success_ratio_tx")
        srx = radio.find("success_ratio_rx")
        if txr is not None:
            txr.text = f"{args.tx_range:.1f}"
        if intr is not None:
            intr.text = f"{args.int_range:.1f}"
        if stx is not None:
            stx.text = f"{args.tx_success:.2f}"
        if srx is not None:
            srx.text = f"{args.rx_success:.2f}"

    events = sim.find("events")
    if events is not None:
        lo = events.find("logoutput")
        if lo is not None:
            lo.text = "120000"

    motes = sim.findall("mote")
    if not motes:
        raise SystemExit("No motes found")

    # Keep first server mote + limited client motes.
    keep = [motes[0]] + motes[1 : 1 + args.clients]
    for mote in motes:
        sim.remove(mote)
    for mote in keep:
        sim.append(mote)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    tree.write(args.output, encoding="UTF-8", xml_declaration=True)
    print(f"Generated {args.output} with {len(keep)-1} clients")


if __name__ == "__main__":
    main()
