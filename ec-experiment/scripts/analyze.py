#!/usr/bin/env python3
"""Turns the raw output of run.sh into the CSVs, tables and plots of the EC experiment report.

    analyze.py <out-root> <dest-dir> [--plots]

<out-root>/<arm>/<run>/ holds meta.json, telemetry.jsonl (OTLP JSON lines of the pq telemetry events of every
beacon node), metrics/<scenario>-{start,end}-node<i>.prom and metrics/<scenario>-{start,end}-wire.txt.

Written to <dest-dir>:
  aggregates.csv    one row per published aggregate and receiving node: latencies from the publication.
  publications.csv  one row per aggregate a node handed to the transport.
  duties.csv        one row per aggregation duty: published, suppressed as already covered, or not served.
  slots.csv         one row per run and slot: aggregates published and suppressed, and when nodes hold a verified one.
  counters.csv      one row per run, scenario and node: WOOF bytes and messages by kind, timeouts, coding CPU, wire bytes.
  blocks.csv        one row per run, slot and node: when the node applied the block of the slot.
  summary.md        the tables of the report.
  cdf-<scenario>-<metric>.png with --plots.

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

    return meta, aggregate_rows, publication_rows, duty_rows, slot_rows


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


def summarize(aggregates, publications, slots, counters, blocks, dest):
    arms = [a for a in ARM_TITLES if any(r["arm"] == a for r in publications)]
    lines = []
    for scenario in SCENARIOS:
        agg_s = [r for r in aggregates if r["scenario"] == scenario]
        if not agg_s:
            continue
        lines += [f"### Scenario {SCENARIO_TITLES[scenario]}", ""]

        lines += [
            "Latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over (aggregate, receiving node) pairs.",
            "Header and rebuilt: every pair. Verified: the pairs whose node verified the proof, which it skips for an",
            "aggregate another one already covers. On gossipsub, header and rebuilt are the arrival of the message.",
            "",
            "| Arm | Runs | Aggregates | Pairs | Header | Rebuilt | Not rebuilt | Verified pairs | Verified | Chunks received, mean |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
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
            lines.append(
                f"| {ARM_TITLES[arm]} | {runs} | {aggs} | {len(rows)} | {trio('header_ms')} | {trio('rebuilt_ms')} | {not_rebuilt} ({100 * not_rebuilt / len(rows):.1f}%) | "
                f"{len(numbers(rows, 'verified_ms'))} | {trio('verified_ms')} | {fmt(sum(chunks) / len(chunks), 1) if chunks else 'n/a'} |"
            )
        lines.append("")

        slot_s = [r for r in slots if r["scenario"] == scenario]
        lines += [
            "Per slot (one committee, four staggered aggregators): aggregates published, and when the nodes that did not",
            "publish first hold a verified aggregate of the slot, in ms after its first publication:",
            "",
            "| Arm | Slots | Published per slot, mean | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | First verified, median node p50 / p95 | First verified, slowest node p50 / p95 | Block applied, s into the slot, p50 / p90 |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for arm in arms:
            rows = [r for r in slot_s if r["arm"] == arm]
            if not rows:
                continue
            published = [r["published"] for r in rows]
            dist = " / ".join(str(sum(1 for p in published if (p == n if n < 4 else p >= 4))) for n in (0, 1, 2, 3, 4))
            med = numbers(rows, "first_verified_p50_ms")
            worst = numbers(rows, "first_verified_max_ms")
            applied = numbers([b for b in blocks if b["scenario"] == scenario and b["arm"] == arm], "applied_s_in_slot")
            lines.append(
                f"| {ARM_TITLES[arm]} | {len(rows)} | {sum(published) / len(rows):.2f} | {dist} | {sum(r['suppressed'] for r in rows) / len(rows):.2f} | {sum(r['missed'] for r in rows) / len(rows):.2f} | "
                f"{fmt(percentile(med, 50))} / {fmt(percentile(med, 95))} | {fmt(percentile(worst, 50))} / {fmt(percentile(worst, 95))} | {fmt(percentile(applied, 50), 2)} / {fmt(percentile(applied, 90), 2)} |"
            )
        lines.append("")

        cnt_s = [r for r in counters if r["scenario"] == scenario]
        if cnt_s:
            lines += [
                "Bytes per node and per slot on the aggregate topic (WOOF messages as encoded: chunks, announcements, requests),",
                "and every beacon-to-beacon byte on the wire (all topics, both directions summed over the node's links):",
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
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def plots(aggregates, slots, dest):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"A": "#1f77b4", "A2": "#17becf", "B32": "#d62728", "B48": "#ff7f0e", "C": "#2ca02c", "D": "#7f7f7f"}
    metrics = [
        ("header_ms", "Time from publication to header received (ms)"),
        ("rebuilt_ms", "Time from publication to proof rebuilt (ms)"),
        ("verified_ms", "Time from publication to verified aggregate (ms)"),
    ]
    for scenario in SCENARIOS:
        rows_s = [r for r in aggregates if r["scenario"] == scenario]
        if not rows_s:
            continue
        for field, title in metrics:
            fig, ax = plt.subplots(figsize=(7.5, 4.5))
            drawn = False
            for arm in ARM_TITLES:
                rows = [r for r in rows_s if r["arm"] == arm]
                values = sorted(numbers(rows, field))
                if not values:
                    continue
                # Pairs that never got there stay below 1: the curve flattens under 100%.
                total = len(rows) if field != "verified_ms" else len(values)
                ys = [(i + 1) / total for i in range(len(values))]
                ax.step(values, ys, where="post", label=f"{ARM_TITLES[arm]} (n={len(values)})", color=colors[arm], linewidth=1.6)
                drawn = True
            if not drawn:
                plt.close(fig)
                continue
            ax.set_xlabel(title)
            ax.set_ylabel("Fraction of (aggregate, node) pairs")
            ax.set_title(f"Scenario {SCENARIO_TITLES[scenario]}")
            ax.set_ylim(0, 1.02)
            ax.set_xlim(left=0)
            ax.grid(True, alpha=0.3)
            ax.legend(loc="lower right", fontsize=8)
            fig.tight_layout()
            fig.savefig(os.path.join(dest, f"cdf-{scenario}-{field.replace('_ms', '')}.png"), dpi=130)
            plt.close(fig)

        slot_rows = [r for r in slots if r["scenario"] == scenario]
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        drawn = False
        for arm in ARM_TITLES:
            values = sorted(numbers([r for r in slot_rows if r["arm"] == arm], "first_verified_max_ms"))
            if not values:
                continue
            ys = [(i + 1) / len(values) for i in range(len(values))]
            ax.step(values, ys, where="post", label=f"{ARM_TITLES[arm]} (n={len(values)} slots)", color=colors[arm], linewidth=1.6)
            drawn = True
        if drawn:
            ax.set_xlabel("Time from the first publication of a slot until every node holds a verified aggregate (ms)")
            ax.set_ylabel("Fraction of slots")
            ax.set_title(f"Scenario {SCENARIO_TITLES[scenario]}")
            ax.set_ylim(0, 1.02)
            ax.set_xlim(left=0)
            ax.grid(True, alpha=0.3)
            ax.legend(loc="lower right", fontsize=8)
            fig.tight_layout()
            fig.savefig(os.path.join(dest, f"cdf-{scenario}-slot-covered.png"), dpi=130)
        plt.close(fig)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out_root")
    p.add_argument("dest")
    p.add_argument("--plots", action="store_true")
    args = p.parse_args()

    os.makedirs(args.dest, exist_ok=True)
    aggregates, publications, duties, slots, counters, blocks = [], [], [], [], [], []
    for arm in sorted(os.listdir(args.out_root)):
        arm_dir = os.path.join(args.out_root, arm)
        if arm not in ARM_TITLES or not os.path.isdir(arm_dir):
            continue
        for run in sorted(os.listdir(arm_dir)):
            run_dir = os.path.join(arm_dir, run)
            if not os.path.exists(os.path.join(run_dir, "meta.json")) or not os.path.exists(os.path.join(run_dir, "telemetry.jsonl")):
                continue
            meta, a, pub, d, s = run_rows(arm, run, run_dir)
            aggregates += a
            publications += pub
            duties += d
            slots += s
            counters += counter_rows(arm, run, run_dir, meta)
            blocks += block_rows(arm, run, run_dir, meta)
            print(f"{arm}/{run}: {len(pub)} publication attempts, {len(a)} aggregate-node pairs", file=sys.stderr)

    write_csv(os.path.join(args.dest, "aggregates.csv"), aggregates)
    write_csv(os.path.join(args.dest, "publications.csv"), publications)
    write_csv(os.path.join(args.dest, "duties.csv"), duties)
    write_csv(os.path.join(args.dest, "slots.csv"), slots)
    write_csv(os.path.join(args.dest, "counters.csv"), counters)
    write_csv(os.path.join(args.dest, "blocks.csv"), blocks)
    print("\n".join(summarize(aggregates, publications, slots, counters, blocks, args.dest)))
    if args.plots:
        plots(aggregates, slots, args.dest)


if __name__ == "__main__":
    main()
