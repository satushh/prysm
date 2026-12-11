# Plan: a testbed that matches the devnets, to measure the announce cap and erasure coding

Written 2026-12-11. Status at the end of this file. Branch `pq-devnet-2-wap-ec`, local only.

## Goal

Exact numbers for two changes to WOOF (EIP-8529), each alone and together, under the conditions that hurt on
pq-devnet-3 and pq-devnet-4:

1. **The announce cap**: `ANNOUNCE_PEERS` = 6, commit `2d8a596` of ethereum/EIPs#12792. A node tells at most six
   peers its `have` per round of `ANNOUNCE_INTERVAL`, taking its peers in turn, instead of telling all of them at once.
2. **Erasure coding**: any 32 of the 64 chunks rebuild the proof (`--woof-ec`, this branch).

The devnet problem to reproduce is the one the cap was proposed for: uplink congestion on small nodes.

## What the devnets are

From `ethpandaops/pq-devnets` (`md/pq-devnet-3.md`, `md/pq-devnet-4.md`, `network-configs/devnet-3/metadata/config.yaml`,
`ansible/inventories/devnet-3/group_vars/all/traffic_control.yaml`, `terraform/devnet-2/nodes.tf`) and the EIP.

| | pq-devnet-2, 3 and 4 (same hosts, only the transport differs) |
|---|---|
| Nodes | 182: 127 supernodes (500 validators, 1 Gbit/s), 30 large (64 validators, 100 / 50 Mbit/s down / up, 15 +- 5 ms added), 25 small (8 validators, 50 / 15 Mbit/s, 40 +- 10 ms added) |
| Validators | 65,536: 96.8% on supernodes, 2.9% on large, 0.3% on small |
| Committees per slot | 1, 2, 4, 8, 16, eight epochs each (`X_COMMITTEE_COUNTS`), four aggregators per committee: 4 to 64 aggregation duties per slot |
| Hosts | DigitalOcean, spread over ten regions on four continents (nyc1, nyc3, tor1, sfo3, lon1, ams3, fra1, blr1, sgp1, syd1) |
| Peers | Client defaults. Prysm: 70 (`--p2p-max-peers` is not set). WOOF uses every topic peer |
| Proofs | "A few hundred kilobytes": 200 kB in the EIP's examples, about 360 KiB for 1,400 signatures |
| Transport | devnet-2 gossipsub, devnet-3 WOOF with pushes (`pq-devnet-2-waggle`), devnet-4 WOOF announce and pull (`pq-devnet-2-wap`, Prysm at `624aa1e`, the base of this branch) |
| Timing | Aggregates due 7.2 s into the slot, aggregators 600 ms apart, as here |

## Why the testbed of REPORT.md cannot show the problem

| | REPORT.md | Needed |
|---|---|---|
| Peers per node | 4 or 9 | Well above 6, or the cap does nothing |
| Small nodes | None: every node at 50 / 100 Mbit/s | The three classes, in the devnet's proportions |
| Load | 1 committee, at most 4 aggregates per slot | Up to 16 committees per slot |
| Latency | 50 to 150 ms per node, a star | Region to region, plus the added latency of the class |
| Scenarios | Loss, withholders | Load. The devnets do not inject loss |

## The devnet model

**Nodes.** 20 Prysm nodes (what the 16 GB Docker VM holds; 30 if it is raised to 24 GB), every node peered with
every other one, so 19 peers each. WOOF uses all of them and gossipsub picks its mesh of 8, as on the devnet.
14 supernodes, 3 large, 3 small. Validators: 65 per supernode, 8 per large, 1 per small (937 of the 1,000 keys
of the Kurtosis key set), which keeps the devnet's shares.

**Load.** `x_committee_counts: [16]`, so about 29 aggregation duties per slot, which is every validator of the
slot. That is the devnet's 8-committee stage in duties (32) and under half of its 16-committee stage (64). Lower
stages with `[4]` and `[1]`. One load level per run: a stage lasts eight epochs
(`config/params/pq.go:11`), too long to rotate inside a run.

**Scale.** The model is smaller than the devnet in three ways that all lighten the uplink of a node: fewer
peers (19 against 70), fewer duties per slot (29 against 64) and smaller proofs (163 kB against about 300 kB).
To keep the load of an uplink where it is on the devnet, every rate is multiplied by a scale L:

| Emulated devnet stage | Local committees | Chunk bytes per slot, local / devnet | Announcements, local / devnet | L | Small up / down | Large up / down | Supernode |
|---|---:|---:|---:|---:|---|---|---|
| 16 committees | 16 | 0.25 | 0.12 | 0.25 | 3.75 / 12.5 Mbit/s | 12.5 / 25 | 250 |
| 8 committees | 16 | 0.49 | 0.25 | 0.5 | 7.5 / 25 | 25 / 50 | 500 |
| 4 committees | 4 | 0.54 | 0.27 | 0.5 | 7.5 / 25 | 25 / 50 | 500 |

Chunk bytes scale with duties and proof size, announcements with duties and peers. At every stage the
announcements weigh about half of what they do on the devnet relative to the chunks, so the measured effect of the
cap on congestion is a lower bound. One run at L = 0.125 checks how it grows. Unscaled rates (L = 1) are run once
as a control: nothing should congest there.

**Latency.** Each node is placed in one of the ten regions, in turn. The one-way delay of a pair is half the
round trip between their regions (table in `scripts/net.sh`, public figures, to be replaced by measured ones),
plus the added latency and jitter of the class of the sender. Shaped per destination on egress, with the rate cap
of the class on the whole uplink and on the downlink.

**No loss, no withholders** in the main runs. Both stay available as options.

## Arms

One image for every WOOF arm, so that an arm is a set of flags. New hidden flags on the beacon node:
`--woof-announce-peers` (0 keeps today's rule: every peer at once), `--woof-push-phase` and
`--woof-request-delay` (the push profile on the WAP image).

| | Announce to all peers (today) | Announce to 6 per round (the proposal) |
|---|---|---|
| WAP, plain chunks | `A` (what devnet-4 would run) | `A-a6` |
| WAP, erasure coding | `B32` | `B32-a6` |
| Pushes, plain chunks | `C` (what devnet-3 runs) | `C-a6` |
| Pushes, erasure coding | `C32` | `C32-a6` |

Plus `D`, gossipsub (devnet-2), as the baseline. Then, on the two WAP arms with the cap, the request limit
lifted (`w64`), since REPORT.md found it to be the bottleneck of pulling with few peers.

Order: the four WAP arms, gossipsub, the four push arms, then the request limit. One run each first (about
20 minutes a run), then two more of each arm that matters.

## What is measured

Per node class (small, large, supernode) and per committee:

- Messages and bytes sent by kind (announcement, request, chunk) per aggregate and per slot: the `woof_*`
  counters, and for gossipsub its traffic telemetry.
- The uplink: bytes of every kind (`tc` class counters), backlog and drops of its queue, sampled five times a
  second on the small nodes.
- Messages dropped by a full send queue of go-waggle (`beacon-chain/p2p/waggle_pq.go:156` does not report them).
- Time for a node to hold a verified aggregate of a committee, median, 95th and 99th percentile, and the share
  held before the next slot starts.
- Signers per aggregate, aggregates published per committee, block arrival, missed duties, request timeouts, CPU.

The headline is a two by two table per profile and class: the change in each of these from the cap, from the
coding, and from both.

## Steps

0. **Build it.**
   1. Announce cap in the engine behind `--woof-announce-peers`, to the letter of the EIP: rounds
      `ANNOUNCE_INTERVAL` apart, at most six peers not yet told per round, peers in turn from a random start per
      aggregate, omitted peers not counted. `beacon-chain/p2p/woof/dissemination.go:100` and
      `beacon-chain/p2p/woof/woof.go:241`. Unit tests. With the flag at 0 the engine behaves as today.
   2. Profile flags (`--woof-push-phase`, `--woof-request-delay`), so one image serves both profiles.
   3. Harness: node classes and validator split (`scripts/gen_args.py`), region latency and class rates with the
      scale L (`scripts/net.sh`), one load window per run and the queue sampler (`scripts/run.sh`).
   4. Analysis per committee and per class (`scripts/analyze.py`): the slot measure of REPORT.md assumes one
      committee.
   5. Capacity test: 20 nodes, 16 committees, healthy chain, memory and CPU headroom.
1. **Smoke run** of `A` and `A-a6` at L = 0.25. Check that the small nodes congest without the cap, and that the
   cap changes the announcement counts as the rule predicts (19 peers: four rounds).
2. **The four WAP arms and gossipsub** at L = 0.25 and 16 committees.
3. **The four push arms.**
4. **Load and scale**: 4 committees at L = 0.5, one arm pair at L = 0.125, the control at L = 1.
5. **Request limit lifted** on the capped WAP arms.
6. **Replicate** what the conclusions rest on, three runs each.
7. **Report**: a section of REPORT.md or its own file, with the two by two tables and one figure.

## To confirm with the devnet

The model rests on these, none of which is public. Each changes a scale, not the design.

- Peers per node, by client and class (70 assumed, from Prysm's default).
- Proof size by committee size (300 kB assumed).
- What was observed: which stage, which metric on the small nodes (uplink bytes by kind, time to a verified
  aggregate, missed aggregates), so that arm `A` of the model can be set against it.
- Whether the added latency of a class applies one way or both.

## Limits known in advance

- 19 peers, not 70 or more: the cap acts over four rounds here and twelve there. The counts are extrapolated with
  the rule, and one run at higher degree would need a larger VM.
- 937 validators, not 65,536: attestations and blobs put almost nothing on the uplinks here.
- Prysm only. Other clients may implement the cap differently where the EIP says SHOULD.
- One host: 20 beacon nodes, 20 geth and 20 validator clients share 14 cores.

## Status

- [x] Plan written (2026-12-11).
- [ ] 0.1 Announce cap behind a flag, with tests.
- [ ] 0.2 Profile flags.
- [ ] 0.3 Harness: classes, regions, scale, load window, queue sampler.
- [ ] 0.4 Analysis per committee and class.
- [ ] 0.5 Capacity test.
- [ ] 1 Smoke run.
- [ ] 2 WAP arms and gossipsub.
- [ ] 3 Push arms.
- [ ] 4 Load and scale.
- [ ] 5 Request limit.
- [ ] 6 Replication.
- [ ] 7 Report.
