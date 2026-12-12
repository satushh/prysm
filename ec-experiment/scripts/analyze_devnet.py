#!/usr/bin/env python3
"""Turns the raw output of the runs of the devnet model (MODEL=devnet of run.sh, see PLAN.md) into CSVs and tables.

    analyze_devnet.py <out-root> <dest-dir>

<out-root>/<arm>/<run>/ is what run.sh writes, with metrics/latency-{start,end}-queues.txt and queue-node<i>.txt.

Written to <dest-dir>:
  held.csv       one row per arm, run and node class: over the (committee, node) pairs where the node did not publish
                 for the committee, how many, how many never held a verified aggregate of it or held it after the next
                 slot started, and the percentiles of the time to hold one after its first publication.
  committees.csv one row per run, slot and committee: aggregates published, suppressed and not served, signers.
  nodes.csv      one row per run and node: class, bytes and messages sent by kind, the uplink and the downlink
                 (bytes, share of the rate, queue waits and drops), timeouts, blocks.
  uplink.csv     one row per run, small or large node and second of the slot: bytes and packets its uplink sent,
                 packets its queue dropped.
  summary.md     the tables: every arm by node class, and the effect of the announce cap and of erasure coding.
With --full, also the rows behind them, which are large:
  coverage.csv   one row per run, slot, committee and node that did not publish for the committee: when the node first
                 held a verified aggregate of the committee, after its first publication, and whether that was before
                 the next slot. Empty if it never did.
  pairs.csv      one row per published aggregate and other node: whole proof and verified latencies, chunk arrivals,
                 outcome.

It differs from analyze.py in two ways: a slot has several committees, each with its own aggregates, and the nodes
are in classes (small, large, supernode) that are reported apart.
"""

import argparse
import csv
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze  # noqa: E402  The readers of the telemetry, the counters and the logs.

percentile, fmt = analyze.percentile, analyze.fmt

SCENARIO = "latency"  # The one window of a devnet run.
CLASSES = ("small", "large", "super")
CLASS_TITLES = {"small": "Small", "large": "Large", "super": "Supernode", "all": "All nodes"}
# Mbit/s of the devnet classes before the scale of the run, as in net.sh.
UP_MBIT = {"small": 15, "large": 50, "super": 1000}
DOWN_MBIT = {"small": 50, "large": 100, "super": 1000}
SLOT_S = 12.0
# The chunks of an aggregate whose arrival is reported: the first, a quarter, a half, and the last ones.
CHUNK_MARKS = (1, 16, 32, 48, 56, 64)
# A queue that takes longer than this to drain delays what it holds more than the latency a class adds.
LONG_WAIT_MS = 100.0

QUEUE_LINE = re.compile(r"Sent (\d+) bytes (\d+) pkt \(dropped (\d+), overlimits (\d+).*?backlog (\d+)([KM]?)b (\d+)p")


def finished(run_dir):
    """Returns whether run.sh ended the run: its log then holds a line "done:". A run in progress, or one that
    failed or was voided by a stall of the machine, does not."""
    path = os.path.join(run_dir, "run.log")
    if not os.path.exists(path):
        return False
    with open(path) as f:
        return any("] done: " in line for line in f)


def node_class(meta, node):
    if str(node) in meta.get("small", "").split():
        return "small"
    if str(node) in meta.get("large", "").split():
        return "large"
    return "super"


def parse_queue(text):
    """Returns (bytes sent, packets sent, dropped, backlog bytes, backlog packets) of a line of tc, None if absent."""
    m = QUEUE_LINE.search(text)
    if not m:
        return None
    backlog = int(m.group(5)) * {"": 1, "K": 1024, "M": 1024 * 1024}[m.group(6)]
    return int(m.group(1)), int(m.group(2)), int(m.group(3)), backlog, int(m.group(7))


def read_queues(path):
    """Returns the queues of a queues file of net.sh, by (node, "up" or "down")."""
    queues = {}
    if not os.path.exists(path):
        return queues
    with open(path) as f:
        for line in f:
            parts = line.split(None, 2)
            if len(parts) == 3 and parts[0].isdigit() and parts[1] in ("up", "down"):
                q = parse_queue(parts[2])
                if q:
                    queues[(int(parts[0]), parts[1])] = q
    return queues


def read_samples(path):
    """Returns the backlog in bytes of every sample of the queues of a node, by "up" and "down"."""
    backlog = {"up": [], "down": []}
    if not os.path.exists(path):
        return backlog
    with open(path) as f:
        for line in f:
            parts = line.split(None, 2)
            if len(parts) == 3 and parts[1] in backlog:
                q = parse_queue(parts[2])
                if q:
                    backlog[parts[1]].append(q[3])
    return backlog


def read_profile(path, genesis, direction="up"):
    """Returns, per second of the slot, the bytes and packets a queue sent and the packets it dropped over the
    samples of a node: {second: [bytes, packets, dropped]}, and the seconds the samples span."""
    samples = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                parts = line.split(None, 2)
                if len(parts) == 3 and parts[1] == direction and parts[0].isdigit():
                    q = parse_queue(parts[2])
                    if q:
                        samples.append((int(parts[0]), q[0], q[1], q[2]))
    profile = defaultdict(lambda: [0, 0, 0])
    for a, b in zip(samples, samples[1:]):
        if b[1] < a[1]:
            continue  # The counters restarted.
        second = (b[0] - genesis) % int(SLOT_S)
        for i in range(3):
            profile[second][i] += b[i + 1] - a[i + 1]
    return profile, (samples[-1][0] - samples[0][0]) if len(samples) > 1 else 0


def run_rows(arm, run, run_dir):
    meta, publications, received, incomplete, duties = analyze.load_run(run_dir)
    nodes = list(range(1, meta["nodes"] + 1))
    start, end = meta["windows"][SCENARIO]
    genesis_ns, slot_ns = meta["genesis_time"] * 10**9, meta["slot_seconds"] * 10**9
    cls = {n: node_class(meta, n) for n in nodes}
    base = {"arm": arm, "run": run}

    # Aggregates published in the window, by slot and committee.
    groups = defaultdict(list)
    for p in publications:
        if start <= p["slot"] < end and p["outcome"] == "accepted" and p["key"] is not None and p["invoked_ns"]:
            groups[(p["slot"], str(p["committee"]))].append(p)

    pair_rows, coverage_rows, committee_rows = [], [], []
    duty_groups = defaultdict(list)
    for d in duties.values():
        if start <= d["slot"] < end:
            duty_groups[(d["slot"], str(d["committee"]))].append(d)

    for (slot, committee), dlist in sorted(duty_groups.items()):
        pubs = sorted(groups.get((slot, committee), []), key=lambda p: p["invoked_ns"])
        origins = {p["node"] for p in pubs}
        first_ns = pubs[0]["invoked_ns"] if pubs else None
        first_verified = {}
        for p in pubs:
            for node in nodes:
                if node == p["node"]:
                    continue
                r = received.get((node, p["key"]))
                proc = r.get("processed") if r else None
                row = dict(base, slot=slot, committee=committee, origin=p["node"], origin_class=cls[p["node"]], node=node, node_class=cls[node],
                           first=int(p is pubs[0]), signers=p["signers"], proof_bytes=p["proof_bytes"], rebuilt_ms="", verified_ms="", outcome="missing", reason="")
                for mark in CHUNK_MARKS:
                    row[f"chunk{mark}_ms"] = ""
                if r is not None:
                    row["rebuilt_ms"] = analyze.ms(r["received_ns"], p["invoked_ns"])
                    row["outcome"] = "rebuilt"
                    # When the node held its first, 16th ... chunk of the aggregate, after the aggregator published.
                    if r.get("first_ns"):
                        for mark in CHUNK_MARKS:
                            if len(r["offsets_us"]) >= mark:
                                row[f"chunk{mark}_ms"] = round((r["first_ns"] + r["offsets_us"][mark - 1] * 1000 - p["invoked_ns"]) / 1e6, 3)
                    if proc is not None:
                        done_ns = proc["finished_ns"] or proc["closed_ns"]
                        row["outcome"], row["reason"] = proc["outcome"], proc["reason"]
                        if proc["outcome"] == "accepted" and done_ns:
                            row["verified_ms"] = analyze.ms(done_ns, p["invoked_ns"])
                            t = (done_ns - first_ns) / 1e6
                            first_verified[node] = min(first_verified.get(node, t), t)
                elif (node, p["key"]) in incomplete:
                    row["outcome"] = "incomplete"
                pair_rows.append(row)

        # Coverage: the nodes that did not publish for the committee. No publication: no node ever holds one.
        first_in_slot_ms = (first_ns - genesis_ns - slot * slot_ns) / 1e6 if first_ns else None
        for node in nodes:
            if node in origins:
                continue
            t = first_verified.get(node)
            coverage_rows.append(dict(
                base, slot=slot, committee=committee, node=node, node_class=cls[node],
                first_verified_ms=round(t, 3) if t is not None else "",
                before_next_slot=int(t is not None and first_in_slot_ms + t < SLOT_S * 1000),
            ))

        outcomes = [d["outcome"] for d in dlist]
        committee_rows.append(dict(
            base, slot=slot, committee=committee, members=max((int(d["members"]) for d in dlist if str(d["members"]).isdigit()), default=""),
            duties=len(dlist), published=outcomes.count("published"), suppressed=outcomes.count("suppressed"),
            not_served=sum(1 for o in outcomes if o not in ("published", "suppressed")),
            first_signers=pubs[0]["signers"] if pubs else "", best_signers=max((int(p["signers"]) for p in pubs if str(p["signers"]).isdigit()), default=""),
            first_published_ms_in_slot=round(first_in_slot_ms, 3) if first_in_slot_ms is not None else "",
        ))

    # Nodes: counters, wire, queue, blocks.
    counters = {r["node"]: r for r in analyze.counter_rows(arm, run, run_dir, meta) if r["scenario"] == SCENARIO}
    blocks = defaultdict(list)
    for b in analyze.block_rows(arm, run, run_dir, meta):
        if b["scenario"] == SCENARIO:
            blocks[b["node"]].append(b["applied_s_in_slot"])
    q0 = read_queues(os.path.join(run_dir, "metrics", f"{SCENARIO}-start-queues.txt"))
    q1 = read_queues(os.path.join(run_dir, "metrics", f"{SCENARIO}-end-queues.txt"))
    slots = end - start
    node_rows = []
    for node in nodes:
        c = counters.get(node, {})
        scale = float(meta.get("scale", 1))
        rate = {"up": UP_MBIT[cls[node]] * 1e6 * scale, "down": DOWN_MBIT[cls[node]] * 1e6 * scale}
        samples = read_samples(os.path.join(run_dir, f"queue-node{node}.txt"))
        row = dict(base, node=node, node_class=cls[node], slots=slots, up_kbit=round(rate["up"] / 1000), down_kbit=round(rate["down"] / 1000))
        for field in ("tx_chunk_bytes", "tx_announce_bytes", "tx_request_bytes", "tx_chunk_msgs", "tx_announce_msgs", "tx_request_msgs",
                      "rx_chunk_bytes", "chunks_kept", "chunks_surplus", "chunks_duplicate", "request_timeouts", "aggregates_published",
                      "gossip_tx_bytes", "gossip_tx_copies", "gossip_rx_copies", "wire_tx_bytes", "wire_rx_bytes", "process_cpu_seconds"):
            row[field] = c.get(field, "")
        for d, wire in (("up", "wire_tx_bytes"), ("down", "wire_rx_bytes")):
            # The time the queue takes to drain at the rate of the link, in ms: what a packet at its end waits.
            waits = [b * 8 / rate[d] * 1000 for b in samples[d]]
            row[f"{d}link_share"] = round(float(row[wire]) * 8 / (slots * SLOT_S * rate[d]), 4) if row[wire] != "" else ""
            row[f"{d}_packets"] = q1[(node, d)][1] - q0[(node, d)][1] if (node, d) in q0 and (node, d) in q1 else ""
            row[f"{d}_dropped"] = q1[(node, d)][2] - q0[(node, d)][2] if (node, d) in q0 and (node, d) in q1 else ""
            row[f"{d}_samples"] = len(waits)
            row[f"{d}_wait_p50_ms"] = round(percentile(waits, 50), 1) if waits else ""
            row[f"{d}_wait_p95_ms"] = round(percentile(waits, 95), 1) if waits else ""
            row[f"{d}_wait_max_ms"] = round(max(waits), 1) if waits else ""
            row[f"{d}_long_wait_share"] = round(sum(1 for w in waits if w > LONG_WAIT_MS) / len(waits), 4) if waits else ""
        row["block_applied_p50_s"] = round(percentile(blocks[node], 50), 3) if blocks[node] else ""
        row["block_applied_p90_s"] = round(percentile(blocks[node], 90), 3) if blocks[node] else ""
        node_rows.append(row)

    # The uplink of the small and large nodes, second by second of the slot.
    profile_rows = []
    for node in nodes:
        if cls[node] == "super":
            continue
        profile, span = read_profile(os.path.join(run_dir, f"queue-node{node}.txt"), meta["genesis_time"])
        if not span:
            continue
        for second in range(int(SLOT_S)):
            b, pk, dr = profile[second]
            profile_rows.append(dict(base, node=node, node_class=cls[node], second=second, slots=round(span / SLOT_S, 2),
                                     up_bytes=b, up_packets=pk, up_dropped=dr))

    return meta, pair_rows, coverage_rows, committee_rows, node_rows, profile_rows


def num(rows, field):
    return [float(r[field]) for r in rows if r.get(field, "") != ""]


def arm_stats(arm, coverage, pairs, committees, nodes):
    """Returns the numbers of an arm, per node class and for all nodes."""
    stats = {}
    cov = [r for r in coverage if r["arm"] == arm]
    nd = [r for r in nodes if r["arm"] == arm]
    cm = [r for r in committees if r["arm"] == arm]
    pr = [r for r in pairs if r["arm"] == arm]
    runs = len({r["run"] for r in nd})
    node_count = len({r["node"] for r in nd})
    slot_count = sum(r["slots"] for r in nd) / max(len({r["node"] for r in nd}), 1)  # Slots over the runs.
    published = sum(r["published"] for r in cm)
    # Aggregates times the nodes that take part in each: the counters of a node cover every aggregate of its window.
    aggregates = published * node_count
    for c in CLASSES + ("all",):
        cc = [r for r in cov if c == "all" or r["node_class"] == c]
        nn = [r for r in nd if c == "all" or r["node_class"] == c]
        held = num(cc, "first_verified_ms")
        node_slots = sum(r["slots"] for r in nn)
        total = lambda f: sum(float(r[f]) for r in nn if r.get(f, "") != "")  # noqa: E731
        woof = any(r.get("tx_chunk_bytes", "") != "" for r in nn)
        topic = total("tx_chunk_bytes") + total("tx_announce_bytes") + total("tx_request_bytes") if woof else total("gossip_tx_bytes")
        mean = lambda f: sum(num(nn, f)) / len(num(nn, f)) if num(nn, f) else float("nan")  # noqa: E731
        worst = lambda f: max(num(nn, f)) if num(nn, f) else float("nan")  # noqa: E731
        stats[c] = {
            "pairs": len(cc),
            "held_p50": percentile(held, 50), "held_p95": percentile(held, 95), "held_p99": percentile(held, 99),
            "never": 100.0 * (len(cc) - len(held)) / len(cc) if cc else float("nan"),
            "late": 100.0 * sum(1 for r in cc if not r["before_next_slot"]) / len(cc) if cc else float("nan"),
            "announce_msgs": total("tx_announce_msgs") / node_slots if woof and node_slots else float("nan"),
            "announce_kb": total("tx_announce_bytes") / node_slots / 1000 if woof and node_slots else float("nan"),
            "request_kb": total("tx_request_bytes") / node_slots / 1000 if woof and node_slots else float("nan"),
            "chunk_kb": total("tx_chunk_bytes") / node_slots / 1000 if woof and node_slots else float("nan"),
            "rx_chunk_kb": total("rx_chunk_bytes") / node_slots / 1000 if woof and node_slots else float("nan"),
            "topic_kb": topic / node_slots / 1000 if node_slots else float("nan"),
            "wire_kb": total("wire_tx_bytes") / node_slots / 1000 if node_slots else float("nan"),
            "wire_rx_kb": total("wire_rx_bytes") / node_slots / 1000 if node_slots else float("nan"),
            "uplink_share": 100.0 * mean("uplink_share"), "downlink_share": 100.0 * mean("downlink_share"),
            "up_long_wait": 100.0 * mean("up_long_wait_share"), "down_long_wait": 100.0 * mean("down_long_wait_share"),
            "up_wait_p95": worst("up_wait_p95_ms"), "down_wait_p95": worst("down_wait_p95_ms"),
            "up_packets": total("up_packets") / node_slots if node_slots else float("nan"),
            "up_dropped": total("up_dropped") / node_slots if node_slots else float("nan"),
            "down_dropped": total("down_dropped") / node_slots if node_slots else float("nan"),
            "timeouts": total("request_timeouts") / node_slots if woof and node_slots else float("nan"),
            "block_p50": percentile(num(nn, "block_applied_p50_s"), 50),
        }
    signers = num(cm, "first_signers")
    stats["net"] = {
        "runs": runs, "slots": slot_count, "committees": len(cm),
        "published": published / len(cm) if cm else float("nan"),
        "not_served": sum(r["not_served"] for r in cm) / len(cm) if cm else float("nan"),
        "no_aggregate": 100.0 * sum(1 for r in cm if r["published"] == 0) / len(cm) if cm else float("nan"),
        "signers": sum(signers) / len(signers) if signers else float("nan"),
        "ignored": 100.0 * sum(1 for r in pr if r["outcome"] == "ignored") / len(pr) if pr else float("nan"),
        "missing": 100.0 * sum(1 for r in pr if r["outcome"] in ("missing", "incomplete")) / len(pr) if pr else float("nan"),
        # Times a node tells a peer about an aggregate: announcements over aggregates, nodes and peers of a node.
        "announce_rounds": sum(float(r["tx_announce_msgs"]) for r in nd if r.get("tx_announce_msgs", "") != "") / (aggregates * (node_count - 1))
                           if aggregates and node_count > 1 and any(r.get("tx_announce_msgs", "") != "" for r in nd) else float("nan"),
        "announce_bytes": (sum(float(r["tx_announce_bytes"]) for r in nd if r.get("tx_announce_bytes", "") != "") / max(sum(float(r["tx_announce_msgs"]) for r in nd if r.get("tx_announce_msgs", "") != ""), 1)),
        "topic_mb_per_aggregate": (sum(float(r["tx_chunk_bytes"]) + float(r["tx_announce_bytes"]) + float(r["tx_request_bytes"]) for r in nd if r.get("tx_chunk_bytes", "") != "")
                                   or sum(float(r["gossip_tx_bytes"]) for r in nd if r.get("gossip_tx_bytes", "") != "")) / published / 1e6 if published else float("nan"),
    }
    return stats


# The profiles: title, arm with plain chunks, arm with erasure coding.
PROFILES = (("Announce and pull (WAP)", "A", "B32"), ("Pushes, then pulls", "C", "C32"))


def arm_title(arm):
    parts = arm.split("-")
    profile = {"A": "WAP", "B32": "WAP + EC", "C": "Pushes", "C32": "Pushes + EC", "D": "Gossipsub"}.get(parts[0], parts[0])
    options = []
    for o in parts[1:]:
        if o.startswith("a"):
            options.append(f"announce to {o[1:]} per round")
        elif o.startswith("w"):
            options.append(f"{o[1:]} requests per peer")
        elif o.startswith("s"):
            options.append(f"{o[1:]} spare requests")
        elif o == "p":
            options.append("every aggregator publishes")
    return f"{arm}: {profile}" + (", " + ", ".join(options) if options else "")


def arm_order(arm):
    parts = arm.split("-")
    return (["D", "A", "B32", "C", "C32"].index(parts[0]) if parts[0] in ("D", "A", "B32", "C", "C32") else 9, len(parts), arm)


def summarize(metas, coverage, pairs, committees, nodes, profiles, dest):
    arms = sorted({r["arm"] for r in nodes}, key=arm_order)
    stats = {a: arm_stats(a, coverage, pairs, committees, nodes) for a in arms}
    lines = []

    one = next(iter(metas.values()))
    lines += [
        "### The network of these runs",
        "",
        f"{one['nodes']} nodes, every node linked to the others. Small nodes: {one.get('small', '')}. Large nodes: {one.get('large', '')}. "
        f"{one.get('committees', '')} committees per slot, proofs of {int(one.get('proof_bytes', 0)):,} bytes. Rates of the devnet classes times {one.get('scale', '')}. "
        f"Queue of a direction of a small or large node: {round(float(one.get('queue_pkts', 0)) * float(one.get('scale', 1)))} packets"
        + (", without jitter." if one.get("no_jitter") else "."),
        "",
        "### Every arm",
        "",
        "| Arm | Runs | Slots | Aggregates per committee | Duties not served per committee | Committees without an aggregate | Signers of the first aggregate | Proofs received then ignored | Proofs never received | MB on the topic per aggregate | Announcements of an aggregate a node sends a peer, requests not counted |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for a in arms:
        n = stats[a]["net"]
        lines.append(f"| {arm_title(a)} | {n['runs']} | {fmt(n['slots'])} | {fmt(n['published'], 2)} | {fmt(n['not_served'], 2)} | {fmt(n['no_aggregate'], 1)}% | {fmt(n['signers'], 1)} | "
                     f"{fmt(n['ignored'])}% | {fmt(n['missing'])}% | {fmt(n['topic_mb_per_aggregate'], 2)} | {fmt(n['announce_rounds'], 1)} |")
    lines.append("")

    for c in ("small", "large", "super", "all"):
        lines += [
            f"### {CLASS_TITLES[c]}",
            "",
            "Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee",
            "published, over the nodes that did not publish for it and came to hold one. Bytes and",
            "messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon",
            "byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds",
            f"after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over {LONG_WAIT_MS:.0f} ms.",
            "It is not the time a packet waits: netem also holds the packets it delays.",
            "",
            "| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for a in arms:
            s = stats[a][c]
            lines.append(
                f"| {arm_title(a)} | {fmt(s['held_p50'])} / {fmt(s['held_p95'])} / {fmt(s['held_p99'])} | {fmt(s['late'], 1)}% | {fmt(s['never'], 1)}% | {fmt(s['announce_msgs'])} | "
                f"{fmt(s['announce_kb'])} / {fmt(s['request_kb'])} / {fmt(s['chunk_kb'])} | {fmt(s['wire_kb'])} | {fmt(s['uplink_share'], 1)}% | {fmt(s['up_wait_p95'])} ms | {fmt(s['up_long_wait'], 1)}% | "
                f"{fmt(s['up_dropped'], 1)} | {fmt(s['wire_rx_kb'])} | {fmt(s['downlink_share'], 1)}% | {fmt(s['down_wait_p95'])} ms | {fmt(s['down_dropped'], 1)} | {fmt(s['timeouts'], 1)} | {fmt(s['block_p50'], 2)} |"
            )
        lines.append("")

    # The uplink of a small node through the slot.
    if profiles:
        lines += ["### The uplink of a small node, second by second", "",
                  "Packets a small node offers its uplink in each second of the slot, per slot, and in brackets the share the queue",
                  "drops. Aggregates are due 7.2 s into the slot, blocks at its start. Sent packets and dropped ones are counted as",
                  "the kernel counts them, and the samples carry whole seconds, so a second is approximate.", "",
                  "| Arm | " + " | ".join(f"{sec} s" for sec in range(int(SLOT_S))) + " |", "|---|" + "---:|" * int(SLOT_S)]
        for a in arms:
            rows = [r for r in profiles if r["arm"] == a and r["node_class"] == "small"]
            if not rows:
                continue
            node_slots = sum(r["slots"] for r in rows if r["second"] == 0)
            cells = []
            for sec in range(int(SLOT_S)):
                sent = sum(r["up_packets"] for r in rows if r["second"] == sec)
                dropped = sum(r["up_dropped"] for r in rows if r["second"] == sec)
                offered = sent + dropped
                cells.append(f"{fmt(offered / node_slots)} ({100.0 * dropped / offered:.0f}%)" if offered and node_slots else "")
            lines.append(f"| {arm_title(a)} | " + " | ".join(cells) + " |")
        lines.append("")

    # The chunks of the first aggregate of a committee, as they arrive.
    lines += ["### Chunk by chunk", "",
              "When a node holds its first, 16th, 32nd ... chunk of the first aggregate of a committee: median, in ms after the",
              "aggregator published. A plain proof needs all 64 chunks, a coded one any 32, and a node stops asking then.", "",
              "| Arm | Class | " + " | ".join(f"Chunk {m}" for m in CHUNK_MARKS) + " | Proof rebuilt |",
              "|---|---|" + "---:|" * (len(CHUNK_MARKS) + 1)]
    for a in arms:
        for c in CLASSES:
            rows = [r for r in pairs if r["arm"] == a and r["node_class"] == c and r.get("first") == 1]
            if not num(rows, "chunk1_ms"):
                continue
            cells = [fmt(percentile(num(rows, f"chunk{m}_ms"), 50)) if num(rows, f"chunk{m}_ms") else "" for m in CHUNK_MARKS]
            lines.append(f"| {arm_title(a)} | {CLASS_TITLES[c]} | " + " | ".join(cells) + f" | {fmt(percentile(num(rows, 'rebuilt_ms'), 50))} |")
    lines.append("")

    # The two by two tables: the announce cap and the erasure coding, alone and together, per cap that was run.
    for profile, plain, coded in PROFILES:
        caps = sorted({a.split("-")[1] for a in arms if a.split("-")[0] in (plain, coded) and len(a.split("-")) == 2 and a.split("-")[1].startswith("a")},
                      key=lambda o: int(o[1:]))
        for cap in caps:
            four = [(plain, "Plain chunks, every peer"), (f"{plain}-{cap}", f"Plain chunks, {cap[1:]} per round"),
                    (coded, "Erasure coding, every peer"), (f"{coded}-{cap}", f"Erasure coding, {cap[1:]} per round")]
            if plain not in stats:
                continue
            lines += [f"### {profile}: the announce cap ({cap[1:]} peers per round) and the erasure coding", "",
                      "Change against the first row of a table in brackets. Runs per row: "
                      + ", ".join(str(stats[a]["net"]["runs"]) if a in stats else "0" for a, _ in four) + ".", ""]
            for c in ("small", "large", "super", "all"):
                lines += [
                    f"{CLASS_TITLES[c]}.",
                    "",
                    "| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |",
                    "|---|---:|---:|---:|---:|---:|---:|---:|",
                ]
                ref = stats[plain][c]
                for a, title in four:
                    if a not in stats:
                        lines.append(f"| {title} | not run | | | | | | |")
                        continue
                    s = stats[a][c]

                    def cell(key, digits=0, s=s, a=a):
                        v = fmt(s[key], digits)
                        if a == plain or not ref[key] or ref[key] != ref[key] or s[key] != s[key]:
                            return v
                        return f"{v} ({100.0 * (s[key] - ref[key]) / ref[key]:+.0f}%)"

                    lines.append(f"| {title} | {cell('held_p50')} | {cell('held_p95')} | {fmt(s['late'], 1)}% | {cell('announce_msgs')} | {cell('wire_kb')} | {cell('up_dropped', 1)} | {cell('timeouts', 1)} |")
                lines.append("")

    # Every run on its own: how far two runs of an arm are apart.
    lines += ["### Run by run", "", "Median time to hold a verified aggregate, ms, by node class.", "",
              "| Arm | Run | Small | Large | Supernode | All |", "|---|---|---:|---:|---:|---:|"]
    for a in arms:
        for run in sorted({r["run"] for r in coverage if r["arm"] == a}):
            rows = [r for r in coverage if r["arm"] == a and r["run"] == run]
            cells = [fmt(percentile(num([r for r in rows if c == "all" or r["node_class"] == c], "first_verified_ms"), 50)) for c in ("small", "large", "super", "all")]
            lines.append(f"| {arm_title(a)} | {run} | " + " | ".join(cells) + " |")
    lines.append("")

    with open(os.path.join(dest, "summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    return lines


HELD_PERCENTILES = (1, 5, 10, 25, 50, 75, 90, 95, 99)


def held_rows(coverage):
    """Returns the distribution of the time to hold a verified aggregate per arm, run and node class."""
    groups = defaultdict(list)
    for r in coverage:
        for c in (r["node_class"], "all"):
            groups[(r["arm"], r["run"], c)].append(r)
    rows = []
    for (arm, run, c), group in sorted(groups.items()):
        held = num(group, "first_verified_ms")
        row = dict(arm=arm, run=run, node_class=c, pairs=len(group), never=len(group) - len(held),
                   late=sum(1 for r in group if not r["before_next_slot"]))
        for q in HELD_PERCENTILES:
            row[f"p{q}_ms"] = round(percentile(held, q), 1) if held else ""
        rows.append(row)
    return rows


FIGURE_NAME = "announce-cap-and-erasure-coding.png"
FIGURE_XMAX = 5.0


def figure(coverage, committees, metas, dest, cap, plain_arms=("A",)):
    """Draws the figure of the devnet model: per profile and node class, the share of (committee, node) pairs where
    the node holds a verified aggregate of the committee against the time since its first aggregator published, with
    and without the announce cap, with and without erasure coding, and on gossipsub."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    ink, ink2, grid, axis = analyze.INK, analyze.INK_SECONDARY, analyze.GRID, analyze.AXIS
    # The fourth hue of the palette, for the arm that also lifts the request limit.
    colors = dict(analyze.FIGURE_COLORS, limit="#f2a600")
    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10, "text.color": ink,
                         "axes.labelcolor": ink2, "xtick.color": ink2, "ytick.color": ink2})

    arms = {r["arm"] for r in coverage}
    profiles = [(title, plain, coded) for title, plain, coded in PROFILES if plain in plain_arms and (plain in arms or coded in arms)]
    if not profiles:
        return None
    classes = ("small", "large", "super")

    def values(arm, c):
        rows = [r for r in coverage if r["arm"] == arm and r["node_class"] == c]
        return sorted(v / 1000.0 for v in num(rows, "first_verified_ms")), len(rows)

    first = num(committees, "first_published_ms_in_slot")
    next_slot = SLOT_S - percentile(first, 50) / 1000.0

    drawn = set()
    fig, axes = plt.subplots(len(profiles), len(classes), figsize=(4.3 * len(classes), 1.5 + 5.6 * len(profiles)), sharex=True, sharey=True, squeeze=False)
    for row_axes, (_, plain, coded) in zip(axes, profiles):
        for ax, c in zip(row_axes, classes):
            handles = []
            # (arm, hue, with the cap, label)
            curves = [(plain, "plain", False, "Plain chunks, every peer"), (f"{plain}-{cap}", "plain", True, f"Plain chunks, {cap[1:]} peers per round"),
                      (coded, "coded", False, "Erasure coding, every peer"), (f"{coded}-{cap}", "coded", True, f"Erasure coding, {cap[1:]} peers per round"),
                      (f"{coded}-w4", "limit", True, "Erasure coding, every peer, 4 requests per peer"),
                      ("D", "gossipsub", True, "Gossipsub")]
            for arm, hue, solid, label in curves:
                if arm not in arms:
                    continue
                vals, total = values(arm, c)
                if not total:
                    continue
                drawn.add(arm)
                xs = [0.0] + vals + [max(FIGURE_XMAX, vals[-1] if vals else 0.0)]
                ys = [0.0] + [100.0 * (i + 1) / total for i in range(len(vals))] + [100.0 * len(vals) / total]
                if solid:
                    ax.step(xs, ys, where="post", color=colors[hue], linewidth=2, solid_joinstyle="round", solid_capstyle="round", zorder=4)
                    if vals and len(vals) >= total / 2:
                        ax.plot([percentile(vals, 50)], [50], marker="o", markersize=7.5, markerfacecolor=colors[hue], markeredgecolor="white", markeredgewidth=2, zorder=5)
                    handle = Line2D([0], [0], color=colors[hue], linewidth=2, marker="o", markersize=6, markeredgecolor="white", markeredgewidth=1.5)
                else:
                    ax.step(xs, ys, where="post", color=colors[hue], linewidth=1.3, linestyle=(0, (4, 2.5)), alpha=0.85, zorder=3)
                    handle = Line2D([0], [0], color=colors[hue], linewidth=1.3, linestyle=(0, (4, 2.5)))
                handles.append((handle, f"{label}: {percentile(vals, 50) / 1:.2f} / {percentile(vals, 95):.2f} s"))

            ax.axvline(next_slot, color=axis, linewidth=1, zorder=1)
            if ax is axes[0][0]:
                ax.text(next_slot - 0.08, 3, "next slot starts", rotation=90, ha="right", va="bottom", fontsize=8.5, color=ink2)
            ax.set_title({"small": "Small nodes", "large": "Large nodes", "super": "Supernodes"}[c], loc="left", fontsize=10.5, fontweight="bold", color=ink, pad=8)
            ax.set_xlim(0, FIGURE_XMAX)
            ax.set_ylim(0, 102)
            ax.set_yticks([0, 25, 50, 75, 100])
            ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
            ax.set_xticks(range(0, int(FIGURE_XMAX) + 1))
            ax.grid(True, color=grid, linewidth=1, zorder=0)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            for side in ("left", "bottom"):
                ax.spines[side].set_color(axis)
            ax.tick_params(length=0, labelbottom=True)
            ax.set_xlabel("Seconds after the first aggregate of the committee is published")
            legend = ax.legend([h for h, _ in handles], [label for _, label in handles], loc="upper left", bbox_to_anchor=(-0.02, -0.17),
                               fontsize=8.8, frameon=False, labelcolor=ink, handlelength=1.8, labelspacing=0.5, borderaxespad=0)
            legend.set_in_layout(False)
        row_axes[0].set_ylabel("Share of (committee, node) pairs")

    rows = len(profiles)
    top, bottom = (0.772, 0.372) if rows == 1 else (0.872, 0.21)
    fig.subplots_adjust(left=0.065, right=0.985, top=top, bottom=bottom, wspace=0.07, hspace=0.8)
    for row_axes, (title, _, _) in zip(axes, profiles):
        box = row_axes[0].get_position()
        fig.text(0.012, box.y1 + (0.064 if rows == 1 else 0.03), title, ha="left", va="bottom", fontsize=11.5, fontweight="bold", color=ink)

    fig.suptitle("Time for a node to hold a verified aggregate of a committee, by node class", x=0.012, y=0.985, ha="left", fontsize=13, fontweight="bold", color=ink)
    fig.text(0.012, 0.985 - (0.052 if rows == 1 else 0.03),
             "Share of (committee, node) pairs where the node holds a verified aggregate proof of the committee, against the time since its first aggregator published.\n"
             "Dashed: every peer is told at once, as today. Solid blue and orange: the announce cap. Dot: the median. Under each panel: median / 95th percentile.",
             ha="left", va="top", fontsize=9.5, color=ink2, linespacing=1.5)

    one = next(iter(metas.values()))
    run_counts = defaultdict(int)
    for (arm, _run) in metas:
        run_counts[arm] += 1
    # The runs behind the curves that are drawn.
    runs = sorted(set(run_counts[a] for a in drawn))
    small, large = len(one.get("small", "").split()), len(one.get("large", "").split())
    fig.text(
        0.012, 0.012,
        f"{one['nodes']} nodes, each linked to the {one['nodes'] - 1} others: {one['nodes'] - small - large} supernodes, {large} large and {small} small, in the regions and behind the shaper of the PQ devnets.\n"
        f"{one.get('committees', '')} committees per slot, padded proofs of {int(one.get('proof_bytes', 0)):,} bytes. Rates, queues and proofs are those of the devnets times {one.get('scale', '')}, the peers of a node over 70.\n"
        f"Runs of {one['windows'][SCENARIO][1] - one['windows'][SCENARIO][0]} slots: {' to '.join(str(r) for r in ([runs[0], runs[-1]] if len(runs) > 1 else runs))} per curve. A committee without an aggregate counts as never held.",
        ha="left", va="bottom", fontsize=8.5, color=ink2, linespacing=1.5)
    path = os.path.join(dest, FIGURE_NAME)
    fig.savefig(path, dpi=170, facecolor="white")
    plt.close(fig)
    return path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out_root")
    p.add_argument("dest")
    p.add_argument("--figure", action="store_true", help="also draw the figure")
    p.add_argument("--full", action="store_true", help="also write pairs.csv and coverage.csv, which are large")
    p.add_argument("--cap", default="a2", help="the announce cap the figure draws, as the option of an arm (default a2)")
    p.add_argument("--profiles", default="A", help="the profiles the figure draws, by their arm with plain chunks: A, C or A,C (default A)")
    args = p.parse_args()

    os.makedirs(args.dest, exist_ok=True)
    metas, pairs, coverage, committees, nodes, profiles = {}, [], [], [], [], []
    for arm in sorted(os.listdir(args.out_root)):
        arm_dir = os.path.join(args.out_root, arm)
        if not os.path.isdir(arm_dir):
            continue
        for run in sorted(os.listdir(arm_dir)):
            run_dir = os.path.join(arm_dir, run)
            if not os.path.exists(os.path.join(run_dir, "meta.json")) or not os.path.exists(os.path.join(run_dir, "telemetry.jsonl")):
                continue
            if not finished(run_dir):
                print(f"{arm}/{run}: left out, it is not finished or it failed", file=sys.stderr)
                continue
            with open(os.path.join(run_dir, "meta.json")) as f:
                if json.load(f).get("model") != "devnet":
                    continue
            meta, pr, cov, cm, nd, pf = run_rows(arm, run, run_dir)
            metas[(arm, run)] = meta
            pairs += pr
            coverage += cov
            committees += cm
            nodes += nd
            profiles += pf
            print(f"{arm}/{run}: {len(cm)} committees, {len(pr)} aggregate-node pairs", file=sys.stderr)

    if not nodes:
        sys.exit("no run of the devnet model under " + args.out_root)
    if args.full:
        analyze.write_csv(os.path.join(args.dest, "pairs.csv"), pairs)
        analyze.write_csv(os.path.join(args.dest, "coverage.csv"), coverage)
    analyze.write_csv(os.path.join(args.dest, "held.csv"), held_rows(coverage))
    analyze.write_csv(os.path.join(args.dest, "committees.csv"), committees)
    analyze.write_csv(os.path.join(args.dest, "nodes.csv"), nodes)
    analyze.write_csv(os.path.join(args.dest, "uplink.csv"), profiles)
    print("\n".join(summarize(metas, coverage, pairs, committees, nodes, profiles, args.dest)))
    if args.figure:
        print(f"figure: {figure(coverage, committees, metas, args.dest, args.cap, tuple(args.profiles.split(',')))}", file=sys.stderr)


if __name__ == "__main__":
    main()
