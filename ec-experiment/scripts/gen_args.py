#!/usr/bin/env python3
"""Writes the ethereum-package@pq arguments of one arm of the EC experiment.

Every arm gets the same network: N Prysm and geth nodes, PQ at genesis, mainnet preset, 12 s slots, one committee
per slot with 4 staggered aggregators. Only the images and the beacon node and validator client flags differ.

The devnet model of PLAN.md adds node classes (--small, --large, the others supernodes), with their own
validator counts, supernodes that only relay (--relays: a beacon node and geth, no validator client), and several
committees per slot (--committees).
"""

import argparse
import json


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--nodes", type=int, default=10)
    p.add_argument("--validators", type=int, default=64, help="validators per node, at most 1000 in total")
    p.add_argument("--small", default="", help="comma-separated nodes (1-based) of the small class")
    p.add_argument("--large", default="", help="comma-separated nodes (1-based) of the large class")
    p.add_argument("--validators-small", type=int, default=1, help="validators of a small node")
    p.add_argument("--validators-large", type=int, default=8, help="validators of a large node")
    p.add_argument("--relays", default="", help="comma-separated nodes (1-based) without validators nor validator client")
    p.add_argument("--committees", type=int, default=1, help="committees per slot, a power of two up to 16")
    p.add_argument("--bn-image", required=True)
    p.add_argument("--vc-image", required=True)
    p.add_argument("--collector", default="", help="OTLP/gRPC URL the beacon nodes export their telemetry events to")
    p.add_argument("--ec-data-chunks", type=int, default=0, help="data chunks of --woof-ec, 0 for no erasure coding")
    p.add_argument("--bn-flag", action="append", default=[], help="extra flag of every beacon node")
    p.add_argument("--withhold", default="", help="comma-separated nodes (1-based) that withhold chunks")
    p.add_argument("--withhold-from-slot", type=int, default=0)
    p.add_argument("--genesis-delay", type=int, default=180)
    p.add_argument("--log-level", default="info")
    args = p.parse_args()

    small = {int(n) for n in args.small.split(",") if n}
    large = {int(n) for n in args.large.split(",") if n}
    relays = {int(n) for n in args.relays.split(",") if n}
    assert not relays & (small | large), "a relay is a supernode"
    validators = {n: 0 if n in relays else args.validators_small if n in small else args.validators_large if n in large else args.validators
                  for n in range(1, args.nodes + 1)}
    assert sum(validators.values()) <= 1000, "the default PQ key set holds 1000 keys"
    withholders = {int(n) for n in args.withhold.split(",") if n}

    participants = []
    for node in range(1, args.nodes + 1):
        cl_flags = list(args.bn_flag)
        # The branches refuse to start a validator client without signing protection records.
        vc_flags = ["--init-signing-protection"]
        if args.ec_data_chunks:
            coding = ["--woof-ec", f"--woof-ec-data-chunks={args.ec_data_chunks}"]
            cl_flags += coding
            vc_flags += coding
        if node in withholders:
            cl_flags += ["--woof-debug-withhold-chunks", f"--woof-debug-withhold-from-slot={args.withhold_from_slot}"]

        participant = {
            "el_type": "geth",
            "cl_type": "prysm",
            "cl_image": args.bn_image,
            "vc_type": "prysm",
            "vc_image": args.vc_image,
            # As on the devnets: only the supernodes subscribe to every subnet.
            "supernode": node not in small and node not in large,
            "validator_count": validators[node],
            "cl_extra_params": cl_flags,
            "vc_extra_params": vc_flags,
        }
        if args.collector:
            participant["telemetry_events"] = ["pq"]
            participant["telemetry_receiver"] = args.collector
        participants.append(participant)

    config = {
        "participants": participants,
        "network_params": {
            "preset": "mainnet",
            "gloas_fork_epoch": 0,
            "pq_fork_epoch": 0,
            "x_committee_counts": [args.committees],
            "genesis_delay": args.genesis_delay,
        },
        "global_log_level": args.log_level,
    }
    # JSON is YAML: the package reads it as is.
    print(json.dumps(config, indent=2))


if __name__ == "__main__":
    main()
