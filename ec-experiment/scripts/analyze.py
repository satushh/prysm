#!/usr/bin/env python3
"""Turns the raw output of run.sh into the CSVs, tables and plots of the EC experiment report.

    analyze.py <out-root> <dest-dir> [--figure]

<out-root>/<arm>/<run>/ holds meta.json, telemetry.jsonl (OTLP JSON lines of the pq telemetry events of every
beacon node), metrics/<scenario>-{start,end}-node<i>.prom and metrics/<scenario>-{start,end}-wire.txt.

Written to <dest-dir>:
  aggregates.csv    one row per published aggregate and receiving node: latencies from the publication.
  publications.csv  one row per aggregate a node handed to the transport.
  duties.csv        one row per aggregation duty: published, suppressed as already covered, or not served.
  slots.csv         one row per run and slot: aggregates published and suppressed, and when nodes hold a verified one.
  counters.csv      one row per run, scenario and node: WOOF bytes and messages by kind, timeouts, coding CPU, wire bytes.
  blocks.csv        one row per run, slot and node: when the node applied the block of the slot.
  coverage.csv      one row per run, slot and node that did not publish: when the node first held a verified aggregate
                    of the slot, after the first publication of the slot. The figure of the report plots it.
  summary.md        the tables of the report.
  ec-vs-no-ec-vs-gossipsub.png, the figure of the report, with --figure.

Times: every node runs on one host, so their clocks are the same clock. The publication time of an aggregate is
the instant its beacon node hands it to the transport (pq.aggregate_publication, invoked), which is when the
WOOF engine pushes its first chunk, or gossipsub its message.
"""

import argparse
import csv
import datetime
import gzip
import json
import math
import os
import re
import sys
from collections import defaultdict

SCENARIOS = ["latency", "loss", "withhold"]
SCENARIO_TITLES = {
    "latency": "(i) latency, jitter and bandwidth",
    "loss": "(ii) + 1% loss",
    "withhold": "(iii) + 20% withholders",
}
ARM_TITLES = {
    "A": "A: WAP, no EC",
    "A2": "A2: WAP, no EC, 2 requests per peer",
    "B32": "B32: WAP + EC, k=32",
    "B48": "B48: WAP + EC, k=48",
    "C": "C: WOOF with pushes, no EC",
    "C32": "C32: WOOF with pushes + EC, k=32",
    "D": "D: gossipsub, whole proof",
}
NOT_RETAINED = 2**32 - 1


# --- OTLP JSON ------------------------------------------------------------------------------------------------


def otlp_value(v):
    """Converts an OTLP AnyValue to a Python value."""
    if "stringValue" in v:
        return v["stringValue"]
    if "intValue" in v:
        return int(v["intValue"])
    if "boolValue" in v:
        return v["boolValue"]
    if "doubleValue" in v:
        return v["doubleValue"]
    if "kvlistValue" in v:
        return {kv["key"]: otlp_value(kv["value"]) for kv in v["kvlistValue"].get("values", [])}
    if "arrayValue" in v:
        return [otlp_value(x) for x in v["arrayValue"].get("values", [])]
    return None


def read_events(path):
    """Yields (node id, event name, attributes) for every log record of a telemetry file."""
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                batch = json.loads(line)
            except json.JSONDecodeError:
                continue  # A line cut by the end of the run.
            for rl in batch.get("resourceLogs", []):
                resource = {kv["key"]: otlp_value(kv["value"]) for kv in rl.get("resource", {}).get("attributes", [])}
                node = resource.get("eth.node.id", "")
                for sl in rl.get("scopeLogs", []):
                    for rec in sl.get("logRecords", []):
                        name = rec.get("eventName") or otlp_value(rec.get("body", {})) or ""
                        attrs = {kv["key"]: otlp_value(kv["value"]) for kv in rec.get("attributes", [])}
                        yield node, name, attrs


def point_ns(p):
    """Returns the Unix time of a telemetry point in nanoseconds, None if the point was not reached."""
    if isinstance(p, dict) and "unix_ns" in p:
        return int(p["unix_ns"])
    return None


def node_index(node_id):
    m = re.match(r"(\d+)-", node_id)
    return int(m.group(1)) if m else 0


def message_key(msg):
    """Returns the identity of an aggregate across nodes."""
    if not isinstance(msg, dict):
        return None
    if msg.get("transport") == "waggle":
        if "woof_header_root" not in msg:
            return None
        return ("waggle", int(msg.get("slot", -1)), int(msg.get("aggregator_index", -1)), msg["woof_header_root"])
    if "gossip_message_id" in msg:
        return ("gossipsub", msg.get("topic", ""), msg["gossip_message_id"])
    return None


def ref_key(ref):
    if isinstance(ref, dict) and "id" in ref:
        return (ref.get("process_id", ""), ref["id"])
    return None


# --- one run ---------------------------------------------------------------------------------------------------


def scenario_of(slot, meta):
    for scenario in meta["scenarios"].split():
        start, end = meta["windows"][scenario]
        if start <= slot < end:
            return scenario
    return None


def load_run(run_dir):
    with open(os.path.join(run_dir, "meta.json")) as f:
        meta = json.load(f)

    publications = []  # Attempts to publish an aggregate.
    received = {}  # (node, key) -> receipt.
    receipt_by_attempt = {}  # attempt ref -> (node, key).
    processed = defaultdict(list)  # receipt attempt ref -> processing summaries.
    incomplete = {}  # (node, key) -> outcome.
    duties = {}  # duty ref -> aggregation duty of a validator of the node.

    for node_id, name, a in read_events(os.path.join(run_dir, "telemetry.jsonl")):
        node = node_index(node_id)
        if name == "pq.aggregate_publication":
            vote = a.get("pq.vote", {}) if isinstance(a.get("pq.vote"), dict) else {}
            result = a.get("pq.result", {}) if isinstance(a.get("pq.result"), dict) else {}
            sizes = a.get("pq.sizes", {}) if isinstance(a.get("pq.sizes"), dict) else {}
            publications.append(
                {
                    "node": node,
                    "key": message_key(a.get("pq.message")),
                    "slot": int(vote.get("slot", -1)),
                    "committee": vote.get("committee_index", ""),
                    "signers": vote.get("signers", ""),
                    "proof_bytes": sizes.get("proof_bytes", ""),
                    "invoked_ns": point_ns(a.get("pq.invoked")) or point_ns(a.get("pq.handoff")),
                    "outcome": result.get("outcome", ""),
                    "reason": result.get("reason", ""),
                }
            )
        elif name == "pq.aggregate_received":
            key = message_key(a.get("pq.message"))
            if key is None:
                continue
            progress = a.get("pq.waggle_progress", {}) if isinstance(a.get("pq.waggle_progress"), dict) else {}
            offsets = progress.get("piece_offsets_us", [])
            first_ns = point_ns(progress.get("first_valid_piece"))
            entry = {
                "received_ns": point_ns(a.get("pq.received")),
                "ready_ns": point_ns(a.get("pq.reconstruction_ready")),
                "header_ns": point_ns(progress.get("header_ready")),
                "first_ns": first_ns,
                "chunks": sum(1 for o in offsets if o != NOT_RETAINED) if offsets else "",
            }
            received.setdefault((node, key), entry)
            ref = ref_key(a.get("pq.attempt"))
            if ref:
                receipt_by_attempt[ref] = (node, key)
        elif name == "pq.aggregate_processed":
            ref = ref_key(a.get("pq.receipt_attempt")) or ref_key(a.get("pq.attempt"))
            if ref:
                processed[ref].append(
                    {
                        "outcome": a.get("pq.outcome", ""),
                        "reason": a.get("pq.reason", ""),
                        "pool": a.get("pq.pool_outcome", ""),
                        "finished_ns": point_ns(a.get("pq.finished")),
                        "closed_ns": point_ns((a.get("pq.closed") or {}).get("at")) if isinstance(a.get("pq.closed"), dict) else None,
                        "verify_ns": int(a["pq.proof_verify_ns"]) if "pq.proof_verify_ns" in a else None,
                    }
                )
        elif name == "pq.aggregate_receive_incomplete":
            key = message_key(a.get("pq.message"))
            if key is not None:
                progress = a.get("pq.waggle_progress", {}) if isinstance(a.get("pq.waggle_progress"), dict) else {}
                offsets = progress.get("piece_offsets_us", [])
                incomplete[(node, key)] = {
                    "outcome": a.get("pq.outcome", ""),
                    "reason": a.get("pq.reason", ""),
                    "header_ns": point_ns(progress.get("header_ready")),
                    "first_ns": point_ns(progress.get("first_valid_piece")),
                    "chunks": sum(1 for o in offsets if o != NOT_RETAINED) if offsets else "",
                }
        elif name == "pq.duty_scheduled" and a.get("pq.kind") == "committee":
            ref = ref_key(a.get("pq.duty"))
            if ref:
                duties.setdefault(ref, {"node": node, "outcome": "open", "reason": ""}).update(
                    {
                        "slot": int(a.get("pq.slot", -1)),
                        "position": a.get("pq.aggregator_position", ""),
                        "committee": a.get("pq.committee_index", ""),
                        "members": a.get("pq.committee_members", ""),
                    }
                )
        elif name == "pq.duty_completed" and a.get("pq.kind") == "committee":
            ref = ref_key(a.get("pq.duty"))
            if ref:
                duties.setdefault(ref, {"node": node, "slot": int(a.get("pq.slot", -1)), "position": "", "committee": "", "members": ""}).update(
                    {
                        "outcome": a.get("pq.outcome", ""),
                        "reason": a.get("pq.reason", ""),
                        "published_ns": point_ns(a.get("pq.published_at")),
                    }
                )

    # The processing summary of each receipt: the first one that closed it.
    for ref, (node, key) in receipt_by_attempt.items():
        summaries = processed.get(ref, [])
        if summaries:
            received[(node, key)]["processed"] = summaries[0]

    return meta, publications, received, incomplete, duties


def hop_distances(nodes, offsets):
    """Returns the number of hops between every two nodes of the topology of net.sh: node i is linked to i +- offsets."""
    n = len(nodes)
    distances = {}
    for a in nodes:
        seen, queue = {a: 0}, [a]
        while queue:
            x = queue.pop(0)
            for o in offsets:
                for y in ((x - 1 + o) % n + 1, (x - 1 - o) % n + 1):
                    if y not in seen:
                        seen[y] = seen[x] + 1
                        queue.append(y)
        for b, d in seen.items():
            distances[(a, b)] = d
    return distances


def ms(a, b):
    if a is None or b is None:
        return ""
    return round((a - b) / 1e6, 3)


def run_rows(arm, run, run_dir):
    meta, publications, received, incomplete, duties = load_run(run_dir)
    nodes = list(range(1, meta["nodes"] + 1))
    withholders = {int(n) for n in meta.get("withhold", "").split(",") if n}
    genesis_ns = meta["genesis_time"] * 10**9
    slot_ns = meta["slot_seconds"] * 10**9
    hops = hop_distances(nodes, [int(o) for o in meta["offsets"].split()])

    aggregate_rows, publication_rows = [], []
    for p in publications:
        scenario = scenario_of(p["slot"], meta)
        published = p["outcome"] == "accepted" and p["key"] is not None
        publication_rows.append(
            {
                "arm": arm,
                "run": run,
                "scenario": scenario or "",
                "slot": p["slot"],
                "committee": p["committee"],
                "origin": p["node"],
                "outcome": "published" if published else (p["outcome"] or "unknown"),
                "reason": p["reason"],
                "signers": p["signers"],
                "proof_bytes": p["proof_bytes"],
                "published_ms_in_slot": ms(p["invoked_ns"], genesis_ns + p["slot"] * slot_ns),
            }
        )
        if not published or scenario is None:
            continue

        for node in nodes:
            if node == p["node"]:
                continue
            row = {
                "arm": arm,
                "run": run,
                "scenario": scenario,
                "slot": p["slot"],
                "origin": p["node"],
                "node": node,
                "hops": hops.get((p["node"], node), ""),
                "node_withholds": int(node in withholders),
                "proof_bytes": p["proof_bytes"],
                "header_ms": "",
                "first_chunk_ms": "",
                "rebuilt_ms": "",
                "processed_ms": "",
                "verified_ms": "",
                "verify_cpu_ms": "",
                "chunks": "",
                "outcome": "missing",
                "reason": "",
            }
            r = received.get((node, p["key"]))
            inc = incomplete.get((node, p["key"]))
            if r is not None:
                # On gossipsub the message carries the header: both arrive together.
                header_ns = r["header_ns"] if r["header_ns"] is not None else r["received_ns"]
                row["header_ms"] = ms(header_ns, p["invoked_ns"])
                row["first_chunk_ms"] = ms(r["first_ns"], p["invoked_ns"])
                row["rebuilt_ms"] = ms(r["received_ns"], p["invoked_ns"])
                row["chunks"] = r["chunks"]
                proc = r.get("processed")
                if proc is None:
                    row["outcome"] = "rebuilt"
                else:
                    done_ns = proc["finished_ns"] or proc["closed_ns"]
                    row["processed_ms"] = ms(done_ns, p["invoked_ns"])
                    row["outcome"] = proc["outcome"]
                    row["reason"] = proc["reason"]
                    if proc["outcome"] == "accepted":
                        row["verified_ms"] = row["processed_ms"]
                    if proc["verify_ns"] is not None:
                        row["verify_cpu_ms"] = round(proc["verify_ns"] / 1e6, 3)
            elif inc is not None:
                row["header_ms"] = ms(inc["header_ns"], p["invoked_ns"])
                row["first_chunk_ms"] = ms(inc["first_ns"], p["invoked_ns"])
                row["chunks"] = inc["chunks"]
                row["outcome"] = "incomplete"
                row["reason"] = inc["reason"] or inc["outcome"]
            aggregate_rows.append(row)

    # Aggregation duties: one per aggregator of a committee, published, suppressed as already covered, or not served.
    duty_rows = []
    for d in duties.values():
        scenario = scenario_of(d["slot"], meta)
        duty_rows.append(
            {
                "arm": arm,
                "run": run,
                "scenario": scenario or "",
                "slot": d["slot"],
                "node": d["node"],
                "position": d["position"],
                "committee": d["committee"],
                "members": d["members"],
                "outcome": d["outcome"],
                "reason": d["reason"],
                "published_ms_in_slot": ms(d.get("published_ns"), genesis_ns + d["slot"] * slot_ns),
            }
        )
    duty_rows.sort(key=lambda r: (r["slot"], str(r["position"])))

    # Per slot: aggregates published and suppressed, and when each node first held a verified aggregate.
    slot_rows = []
    by_slot = defaultdict(list)
    for row in duty_rows:
        if row["scenario"]:
            by_slot[(row["scenario"], row["slot"])].append(row)
    first_verified = defaultdict(dict)  # (scenario, slot) -> node -> ms after the first publication of the slot.
    first_pub = {}
    for p in publications:
        scenario = scenario_of(p["slot"], meta)
        if scenario and p["outcome"] == "accepted" and p["invoked_ns"]:
            k = (scenario, p["slot"])
            first_pub[k] = min(first_pub.get(k, p["invoked_ns"]), p["invoked_ns"])
    pubs_by_key = {p["key"]: p for p in publications if p["key"] is not None}
    for (node, key), r in received.items():
        p = pubs_by_key.get(key)
        proc = r.get("processed")
        if p is None or proc is None or proc["outcome"] != "accepted":
            continue
        scenario = scenario_of(p["slot"], meta)
        k = (scenario, p["slot"])
        if scenario is None or k not in first_pub:
            continue
        done_ns = proc["finished_ns"] or proc["closed_ns"]
        if done_ns is None:
            continue
        t = (done_ns - first_pub[k]) / 1e6
        first_verified[k][node] = min(first_verified[k].get(node, t), t)

    coverage_rows = []
    for (scenario, slot), rows in sorted(by_slot.items()):
        published = [r for r in rows if r["outcome"] == "published"]
        suppressed = [r for r in rows if r["outcome"] == "suppressed"]
        # A duty without an outcome: the validator client did not submit its aggregate.
        missed = [r for r in rows if r["outcome"] not in ("published", "suppressed")]
        origins = {r["node"] for r in published}
        covered = first_verified.get((scenario, slot), {})
        # Nodes that published an aggregate hold it verified at once.
        others = [n for n in nodes if n not in origins]
        times = [covered[n] for n in others if n in covered]
        if (scenario, slot) in first_pub:
            for n in others:
                coverage_rows.append(
                    {
                        "arm": arm,
                        "run": run,
                        "scenario": scenario,
                        "slot": slot,
                        "node": n,
                        "node_withholds": int(n in withholders),
                        "first_verified_ms": round(covered[n], 3) if n in covered else "",
                    }
                )
        slot_rows.append(
            {
                "arm": arm,
                "run": run,
                "scenario": scenario,
                "slot": slot,
                "published": len(published),
                "suppressed": len(suppressed),
                "missed": len(missed),
                "duties": len(rows),
                "nodes_with_verified": len(times) + len(origins),
                "nodes": len(nodes),
                "first_verified_p50_ms": round(percentile(times, 50), 3) if times else "",
                "first_verified_max_ms": round(max(times), 3) if times else "",
            }
        )

    return meta, aggregate_rows, publication_rows, duty_rows, slot_rows, coverage_rows


# --- blocks ----------------------------------------------------------------------------------------------------

BLOCK_LINE = re.compile(r"^\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d+)\]\s+INFO blockchain: Finished applying state transition .* slot=(\d+)")


def block_rows(arm, run, run_dir, meta):
    """Returns when each node applied the block of each slot, in seconds into the slot, from the beacon node logs."""
    rows = []
    for node in range(1, meta["nodes"] + 1):
        path = os.path.join(run_dir, "logs", f"cl-{node}.log.gz")
        if not os.path.exists(path):
            continue
        seen = set()
        with gzip.open(path, "rt", errors="replace") as f:
            for line in f:
                m = BLOCK_LINE.match(line)
                if not m:
                    continue
                slot = int(m.group(2))
                scenario = scenario_of(slot, meta)
                if scenario is None or slot in seen:
                    continue
                seen.add(slot)
                at = datetime.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S.%f").replace(tzinfo=datetime.timezone.utc).timestamp()
                rows.append(
                    {
                        "arm": arm,
                        "run": run,
                        "scenario": scenario,
                        "slot": slot,
                        "node": node,
                        "applied_s_in_slot": round(at - meta["genesis_time"] - slot * meta["slot_seconds"], 3),
                    }
                )
    return rows


# --- counters --------------------------------------------------------------------------------------------------

PROM_LINE = re.compile(r"^([a-zA-Z_:][a-zA-Z0-9_:]*)(\{[^}]*\})?\s+([0-9eE.+-]+|NaN)$")


def read_prom(path):
    values = {}
    if not os.path.exists(path):
        return values
    with open(path) as f:
        for line in f:
            m = PROM_LINE.match(line.strip())
            if m:
                values[m.group(1) + (m.group(2) or "")] = float(m.group(3))
    return values


def read_wire(path):
    wire = {}
    if not os.path.exists(path):
        return wire
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 3 and parts[0].isdigit():
                wire[int(parts[0])] = (int(parts[1]), int(parts[2]))
    return wire


COUNTERS = {
    "tx_chunk_bytes": 'woof_message_bytes_sent_total{kind="chunk"}',
    "tx_announce_bytes": 'woof_message_bytes_sent_total{kind="announce"}',
    "tx_request_bytes": 'woof_message_bytes_sent_total{kind="request"}',
    "rx_chunk_bytes": 'woof_message_bytes_received_total{kind="chunk"}',
    "rx_announce_bytes": 'woof_message_bytes_received_total{kind="announce"}',
    "rx_request_bytes": 'woof_message_bytes_received_total{kind="request"}',
    "tx_chunk_msgs": 'woof_messages_sent_total{kind="chunk"}',
    "tx_announce_msgs": 'woof_messages_sent_total{kind="announce"}',
    "tx_request_msgs": 'woof_messages_sent_total{kind="request"}',
    "rx_chunk_msgs": 'woof_messages_received_total{kind="chunk"}',
    "chunks_kept": 'woof_chunks_received_total{result="kept"}',
    "chunks_surplus": 'woof_chunks_received_total{result="surplus"}',
    "chunks_duplicate": 'woof_chunks_received_total{result="duplicate"}',
    "request_timeouts": "woof_request_timeouts_total",
    "aggregates_published": 'woof_aggregates_total{event="published"}',
    "aggregates_rebuilt": 'woof_aggregates_total{event="rebuilt"}',
    "aggregates_invalid": 'woof_aggregates_total{event="invalid"}',
    "rs_encode_seconds": 'pq_proof_chunk_coding_duration_seconds_sum{op="encode"}',
    "rs_encode_calls": 'pq_proof_chunk_coding_duration_seconds_count{op="encode"}',
    "rs_decode_seconds": 'pq_proof_chunk_coding_duration_seconds_sum{op="decode"}',
    "rs_decode_calls": 'pq_proof_chunk_coding_duration_seconds_count{op="decode"}',
    "process_cpu_seconds": "process_cpu_seconds_total",
}


def counter_rows(arm, run, run_dir, meta):
    rows = []
    withholders = {int(n) for n in meta.get("withhold", "").split(",") if n}
    for scenario in meta["scenarios"].split():
        wire_start = read_wire(os.path.join(run_dir, "metrics", f"{scenario}-start-wire.txt"))
        wire_end = read_wire(os.path.join(run_dir, "metrics", f"{scenario}-end-wire.txt"))
        start_slot, end_slot = meta["windows"][scenario]
        for node in range(1, meta["nodes"] + 1):
            start = read_prom(os.path.join(run_dir, "metrics", f"{scenario}-start-node{node}.prom"))
            end = read_prom(os.path.join(run_dir, "metrics", f"{scenario}-end-node{node}.prom"))
            row = {
                "arm": arm,
                "run": run,
                "scenario": scenario,
                "node": node,
                "node_withholds": int(node in withholders),
                "slots": end_slot - start_slot,
            }
            for name, metric in COUNTERS.items():
                if metric in end or metric in start:
                    row[name] = round(end.get(metric, 0.0) - start.get(metric, 0.0), 6)
                else:
                    row[name] = ""
            if node in wire_start and node in wire_end:
                row["wire_tx_bytes"] = wire_end[node][0] - wire_start[node][0]
                row["wire_rx_bytes"] = wire_end[node][1] - wire_start[node][1]
            else:
                row["wire_tx_bytes"] = row["wire_rx_bytes"] = ""
            rows.append(row)
    return rows


# --- summary ---------------------------------------------------------------------------------------------------


def percentile(values, q):
    """Linear interpolation percentile of a list of numbers."""
    if not values:
        return float("nan")
    s = sorted(values)
    pos = (len(s) - 1) * q / 100.0
    lo, hi = math.floor(pos), math.ceil(pos)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def fmt(x, digits=0):
    if x == "" or x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return f"{x:,.{digits}f}"


def numbers(rows, field):
    return [float(r[field]) for r in rows if r[field] != ""]


def summarize(aggregates, publications, slots, counters, blocks, coverage, dest):
    arms = [a for a in ARM_TITLES if any(r["arm"] == a for r in publications)]
    lines = []

    # Every arm on one line per scenario.
    lines += [
        "### Every arm at a glance",
        "",
        "Times in ms as p50 / p95. Bytes per aggregate are summed over the ten nodes; gossipsub has no such counter.",
        "",
        "| Scenario | Arm | Runs | Node holds a verified aggregate of the slot | Whole proof of an aggregate at a node | Published per slot | Suppressed per slot | kB per aggregate on the topic | Request timeouts per aggregate |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for scenario in SCENARIOS:
        for arm in arms:
            cov = [c for c in coverage if c["scenario"] == scenario and c["arm"] == arm]
            rows = [r for r in aggregates if r["scenario"] == scenario and r["arm"] == arm]
            slot_rows = [r for r in slots if r["scenario"] == scenario and r["arm"] == arm]
            if not rows or not slot_rows:
                continue
            held, whole = numbers(cov, "first_verified_ms"), numbers(rows, "rebuilt_ms")
            published = sum(r["published"] for r in slot_rows)
            cnt = [r for r in counters if r["scenario"] == scenario and r["arm"] == arm and r["tx_chunk_bytes"] != ""]
            if cnt and published:
                sent = sum(float(r["tx_chunk_bytes"]) + float(r["tx_announce_bytes"]) + float(r["tx_request_bytes"]) for r in cnt)
                per_aggregate = fmt(sent / published / 1000)
                timeouts = fmt(sum(float(r["request_timeouts"]) for r in cnt) / published, 1)
            else:
                per_aggregate = timeouts = "n/a"
            lines.append(
                f"| {SCENARIO_TITLES[scenario]} | {ARM_TITLES[arm]} | {len({r['run'] for r in rows})} | {fmt(percentile(held, 50))} / {fmt(percentile(held, 95))} | "
                f"{fmt(percentile(whole, 50))} / {fmt(percentile(whole, 95))} | {published / len(slot_rows):.2f} | {sum(r['suppressed'] for r in slot_rows) / len(slot_rows):.2f} | {per_aggregate} | {timeouts} |"
            )
    lines.append("")

    for scenario in SCENARIOS:
        agg_s = [r for r in aggregates if r["scenario"] == scenario]
        if not agg_s:
            continue
        lines += [f"### Scenario {SCENARIO_TITLES[scenario]}", ""]

        lines += [
            "Per aggregate and node: latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over",
            "(aggregate, receiving node) pairs. Header and whole proof: the pairs where it arrived. Verified: the pairs",
            "whose node verified the proof, which a node skips for an aggregate another one already covers. On gossipsub the",
            "header and the proof arrive together, and a node does not forward an aggregate it holds a covering one for,",
            "so some pairs never get it.",
            "",
            "| Arm | Runs | Aggregates | Pairs | Header | Whole proof | Whole proof, p50 of each run | Never got the proof | Verified pairs | Verified | Chunks held when rebuilt, mean |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for arm in arms:
            rows = [r for r in agg_s if r["arm"] == arm]
            if not rows:
                continue
            runs = len({r["run"] for r in rows})
            aggs = len({(r["run"], r["slot"], r["origin"]) for r in rows})
            trio = lambda f: " / ".join(fmt(percentile(numbers(rows, f), q)) for q in (50, 95, 99))
            not_rebuilt = sum(1 for r in rows if r["rebuilt_ms"] == "")
            chunks = numbers(rows, "chunks")
            by_run = " / ".join(fmt(percentile(numbers([r for r in rows if r["run"] == run], "rebuilt_ms"), 50)) for run in sorted({r["run"] for r in rows}))
            lines.append(
                f"| {ARM_TITLES[arm]} | {runs} | {aggs} | {len(rows)} | {trio('header_ms')} | {trio('rebuilt_ms')} | {by_run} | {not_rebuilt} ({100 * not_rebuilt / len(rows):.1f}%) | "
                f"{len(numbers(rows, 'verified_ms'))} | {trio('verified_ms')} | {fmt(sum(chunks) / len(chunks), 1) if chunks else 'n/a'} |"
            )
        lines.append("")

        lines += [
            "The same latency to the whole proof, by the number of hops between the aggregator and the node, as p50 / p95 in ms:",
            "",
            "| Arm | 1 hop | 2 hops | 3 hops |",
            "|---|---:|---:|---:|",
        ]
        for arm in arms:
            rows = [r for r in agg_s if r["arm"] == arm]
            if not rows:
                continue
            cells = []
            for h in (1, 2, 3):
                at = numbers([r for r in rows if r["hops"] == h], "rebuilt_ms")
                cells.append(f"{fmt(percentile(at, 50))} / {fmt(percentile(at, 95))}")
            lines.append(f"| {ARM_TITLES[arm]} | " + " | ".join(cells) + " |")
        lines.append("")

        slot_s = [r for r in slots if r["scenario"] == scenario]
        lines += [
            "Per slot (one committee, four aggregators staggered by 600 ms): aggregates published, and the time until a node",
            "that did not publish holds a verified aggregate of the slot, in ms after the first publication of the slot.",
            "This is what the figure plots.",
            "",
            "| Arm | Slots | Published per slot, mean | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | Node holds a verified aggregate, p50 / p95 / p99 | p50 of each run | Never | Every node holds one, p50 / p95 | Block applied, s into the slot, p50 / p90 |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for arm in arms:
            rows = [r for r in slot_s if r["arm"] == arm]
            if not rows:
                continue
            published = [r["published"] for r in rows]
            dist = " / ".join(str(sum(1 for p in published if (p == n if n < 4 else p >= 4))) for n in (0, 1, 2, 3, 4))
            worst = numbers(rows, "first_verified_max_ms")
            applied = numbers([b for b in blocks if b["scenario"] == scenario and b["arm"] == arm], "applied_s_in_slot")
            cov = [c for c in coverage if c["scenario"] == scenario and c["arm"] == arm]
            held = numbers(cov, "first_verified_ms")
            never = len(cov) - len(held)
            held_by_run = " / ".join(fmt(percentile(numbers([c for c in cov if c["run"] == run], "first_verified_ms"), 50)) for run in sorted({c["run"] for c in cov}))
            lines.append(
                f"| {ARM_TITLES[arm]} | {len(rows)} | {sum(published) / len(rows):.2f} | {dist} | {sum(r['suppressed'] for r in rows) / len(rows):.2f} | {sum(r['missed'] for r in rows) / len(rows):.2f} | "
                f"{fmt(percentile(held, 50))} / {fmt(percentile(held, 95))} / {fmt(percentile(held, 99))} | {held_by_run} | {never} of {len(cov)} | {fmt(percentile(worst, 50))} / {fmt(percentile(worst, 95))} | {fmt(percentile(applied, 50), 2)} / {fmt(percentile(applied, 90), 2)} |"
            )
        lines.append("")

        cnt_s = [r for r in counters if r["scenario"] == scenario]
        if cnt_s:
            lines += [
                "Bytes per node and per slot: WOOF messages on the aggregate topic as encoded (chunks, announcements, requests),",
                "and every beacon-to-beacon byte on the wire, all protocols and topics, which is the measure gossipsub shares:",
                "",
                "| Arm | Sent: chunks | Sent: announcements | Sent: requests | Received: chunks | Sent total, mean (max node) | Wire sent, mean (max node) | Wire received, mean | Request timeouts per slot | RS encode / decode CPU per slot, ms |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
            for arm in arms:
                rows = [r for r in cnt_s if r["arm"] == arm]
                if not rows:
                    continue

                def per_slot(field):
                    vals = [float(r[field]) / r["slots"] for r in rows if r[field] != ""]
                    return vals

                def mean(vals):
                    return sum(vals) / len(vals) if vals else float("nan")

                tx = [
                    (float(r["tx_chunk_bytes"]) + float(r["tx_announce_bytes"]) + float(r["tx_request_bytes"])) / r["slots"]
                    for r in rows
                    if r["tx_chunk_bytes"] != ""
                ]
                wire_tx, wire_rx = per_slot("wire_tx_bytes"), per_slot("wire_rx_bytes")
                timeouts = per_slot("request_timeouts")
                enc, dec = per_slot("rs_encode_seconds"), per_slot("rs_decode_seconds")
                lines.append(
                    f"| {ARM_TITLES[arm]} | {fmt(mean(per_slot('tx_chunk_bytes')))} | {fmt(mean(per_slot('tx_announce_bytes')))} | {fmt(mean(per_slot('tx_request_bytes')))} | {fmt(mean(per_slot('rx_chunk_bytes')))} | "
                    f"{fmt(mean(tx))} ({fmt(max(tx) if tx else float('nan'))}) | {fmt(mean(wire_tx))} ({fmt(max(wire_tx) if wire_tx else float('nan'))}) | {fmt(mean(wire_rx))} | "
                    f"{fmt(mean(timeouts), 3)} | {fmt(1000 * mean(enc), 3)} / {fmt(1000 * mean(dec), 3)} |"
                )
            lines.append("")

            lines += [
                "Per published aggregate, summed over the ten nodes: bytes on the aggregate topic, chunks a node received",
                "(new before it rebuilt the proof / new after / already held), and request timeouts:",
                "",
                "| Arm | Aggregates | kB per aggregate | of which chunks / announcements / requests, kB | Chunks received per node: kept / surplus / duplicate | Request timeouts per aggregate |",
                "|---|---:|---:|---:|---:|---:|",
            ]
            for arm in arms:
                rows = [r for r in cnt_s if r["arm"] == arm and r["tx_chunk_bytes"] != ""]
                published = sum(r["published"] for r in slot_s if r["arm"] == arm)
                if not rows or not published:
                    continue
                total = lambda field: sum(float(r[field]) for r in rows if r[field] != "")
                chunk, announce, request = total("tx_chunk_bytes"), total("tx_announce_bytes"), total("tx_request_bytes")
                nodes = len({r["node"] for r in rows})
                lines.append(
                    f"| {ARM_TITLES[arm]} | {published} | {fmt((chunk + announce + request) / published / 1000)} | {fmt(chunk / published / 1000)} / {fmt(announce / published / 1000, 1)} / {fmt(request / published / 1000, 1)} | "
                    f"{fmt(total('chunks_kept') / published / nodes, 1)} / {fmt(total('chunks_surplus') / published / nodes, 1)} / {fmt(total('chunks_duplicate') / published / nodes, 1)} | {fmt(total('request_timeouts') / published, 1)} |"
                )
            lines.append("")

    with open(os.path.join(dest, "summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def write_csv(path, rows):
    if not rows:
        return
    fields = list(rows[0].keys())
    for r in rows:
        for k in r:
            if k not in fields:
                fields.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


# The figure of the report. Three series: the fixed order of the first three categorical slots of a palette
# checked for colour-blind separation on every pair, as the panels are small multiples.
FIGURE_SERIES = [
    ("A", "WAP, no erasure coding", "#257de0"),
    ("B32", "WAP + erasure coding (any 32 of 64 chunks)", "#f47230"),
    ("D", "Gossipsub, whole proof", "#00b894"),
]
FIGURE_NAME = "ec-vs-no-ec-vs-gossipsub.png"
INK, INK_SECONDARY, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


def figure(coverage, dest):
    """Draws the one figure of the report: per scenario, the share of (slot, node) pairs that hold a verified
    aggregate of the slot against the time since the first aggregator published, with and without erasure coding,
    and on gossipsub. The nodes that published an aggregate of the slot are left out."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    plt.rcParams.update(
        {
            "font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"],
            "font.size": 10,
            "text.color": INK,
            "axes.labelcolor": INK_SECONDARY,
            "xtick.color": INK_SECONDARY,
            "ytick.color": INK_SECONDARY,
        }
    )

    scenarios = [sc for sc in SCENARIOS if any(r["scenario"] == sc and r["arm"] in {a for a, _, _ in FIGURE_SERIES} for r in coverage)]
    if not scenarios:
        return None

    series = {}
    for scenario in scenarios:
        for arm, _, _ in FIGURE_SERIES:
            rows = [r for r in coverage if r["scenario"] == scenario and r["arm"] == arm]
            if rows:
                series[(scenario, arm)] = (sorted(v / 1000.0 for v in numbers(rows, "first_verified_ms")), len(rows))

    # One time axis for every panel, up to where the slowest series is all but complete.
    xmax = max(1.0, max(percentile(values, 99) for values, _ in series.values() if values))
    xmax = float(math.ceil(xmax))

    fig, axes = plt.subplots(1, len(scenarios), figsize=(4.1 * len(scenarios), 6.8), sharex=True, sharey=True)
    if len(scenarios) == 1:
        axes = [axes]

    for ax, scenario in zip(axes, scenarios):
        handles = []
        for arm, name, color in FIGURE_SERIES:
            if (scenario, arm) not in series:
                continue
            values, total = series[(scenario, arm)]
            xs = [0.0] + values + [max(xmax, values[-1])]
            ys = [0.0] + [100.0 * (i + 1) / total for i in range(len(values))] + [100.0 * len(values) / total]
            ax.step(xs, ys, where="post", color=color, linewidth=2, solid_joinstyle="round", solid_capstyle="round", zorder=3)
            p50, p95 = percentile(values, 50), percentile(values, 95)
            ax.plot([p50], [50], marker="o", markersize=8, markerfacecolor=color, markeredgecolor="white", markeredgewidth=2, zorder=4)
            handles.append((Line2D([0], [0], color=color, linewidth=2, marker="o", markersize=6, markeredgecolor="white", markeredgewidth=1.5), f"{name}\nmedian {p50:.1f} s, 95th percentile {p95:.1f} s"))

        ax.set_title(SCENARIO_TITLES[scenario], loc="left", fontsize=10.5, fontweight="bold", color=INK, pad=8)
        ax.set_xlim(0, xmax)
        ax.set_ylim(0, 102)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
        ax.set_xticks(range(0, int(xmax) + 1, 1 if xmax <= 10 else 2))
        ax.grid(True, color=GRID, linewidth=1, zorder=0)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(AXIS)
        ax.tick_params(length=0)
        ax.set_xlabel("Seconds after the first aggregate of the slot is published")

        # The key of the panel, under it: a legend that also carries the two numbers worth reading off each curve.
        if (scenario, "D") not in series and any(k[1] == "D" for k in series):
            handles.append((Line2D([], [], linestyle="none"), "Gossipsub: no withholding scenario"))
        legend = ax.legend(
            [h for h, _ in handles],
            [label for _, label in handles],
            loc="upper left",
            bbox_to_anchor=(-0.02, -0.2),
            fontsize=9,
            frameon=False,
            labelcolor=INK,
            handlelength=1.8,
            labelspacing=0.9,
            borderaxespad=0,
        )
        legend.set_in_layout(False)

    axes[0].set_ylabel("Share of (slot, node) pairs")
    fig.suptitle("Time for a node to hold a verified aggregate of the slot", x=0.012, y=0.975, ha="left", fontsize=13, fontweight="bold", color=INK)
    fig.text(
        0.012,
        0.922,
        "Share of (slot, node) pairs where the node holds a verified aggregate proof of the slot's committee, against the time since the first aggregator published. Dot: the median.",
        ha="left",
        fontsize=9.5,
        color=INK_SECONDARY,
    )
    runs = len({(r["arm"], r["run"]) for r in coverage if r["arm"] == FIGURE_SERIES[0][0]})
    slots = len({(r["run"], r["slot"]) for r in coverage if r["arm"] == FIGURE_SERIES[0][0] and r["scenario"] == scenarios[0]})
    fig.text(
        0.012,
        0.02,
        "WAP: WOOF over Waggle, announce and pull. Each scenario adds to the one before it.\n"
        f"{runs} runs of {slots // max(runs, 1)} slots per panel and series; 10 nodes with 4 peers each, 50 to 150 ms one-way delay, 50/100 Mbit/s, real proofs of about 162 kB.",
        ha="left",
        va="bottom",
        fontsize=8.5,
        color=INK_SECONDARY,
        linespacing=1.5,
    )
    fig.subplots_adjust(left=0.065, right=0.985, top=0.825, bottom=0.41, wspace=0.07)
    path = os.path.join(dest, FIGURE_NAME)
    fig.savefig(path, dpi=170, facecolor="white")
    plt.close(fig)
    return path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out_root")
    p.add_argument("dest")
    p.add_argument("--figure", action="store_true", help="also draw the figure of the report")
    args = p.parse_args()

    os.makedirs(args.dest, exist_ok=True)
    aggregates, publications, duties, slots, counters, blocks, coverage = [], [], [], [], [], [], []
    for arm in sorted(os.listdir(args.out_root)):
        arm_dir = os.path.join(args.out_root, arm)
        if arm not in ARM_TITLES or not os.path.isdir(arm_dir):
            continue
        for run in sorted(os.listdir(arm_dir)):
            run_dir = os.path.join(arm_dir, run)
            if not os.path.exists(os.path.join(run_dir, "meta.json")) or not os.path.exists(os.path.join(run_dir, "telemetry.jsonl")):
                continue
            meta, a, pub, d, s, cov = run_rows(arm, run, run_dir)
            aggregates += a
            publications += pub
            duties += d
            slots += s
            coverage += cov
            counters += counter_rows(arm, run, run_dir, meta)
            blocks += block_rows(arm, run, run_dir, meta)
            print(f"{arm}/{run}: {len(pub)} publication attempts, {len(a)} aggregate-node pairs", file=sys.stderr)

    write_csv(os.path.join(args.dest, "aggregates.csv"), aggregates)
    write_csv(os.path.join(args.dest, "publications.csv"), publications)
    write_csv(os.path.join(args.dest, "duties.csv"), duties)
    write_csv(os.path.join(args.dest, "slots.csv"), slots)
    write_csv(os.path.join(args.dest, "counters.csv"), counters)
    write_csv(os.path.join(args.dest, "blocks.csv"), blocks)
    write_csv(os.path.join(args.dest, "coverage.csv"), coverage)
    print("\n".join(summarize(aggregates, publications, slots, counters, blocks, coverage, args.dest)))
    if args.figure:
        print(f"figure: {figure(coverage, args.dest)}", file=sys.stderr)


if __name__ == "__main__":
    main()
