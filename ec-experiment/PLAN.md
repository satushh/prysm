# Plan: a testbed that matches the devnets, to measure the announce cap and erasure coding

Written 2026-12-11, revised the same day after the first smoke runs. Status at the end of this file. Branch
`pq-devnet-2-wap-ec`, local only.

## Goal

Exact numbers for two changes to WOOF (EIP-8529), each alone and together, under the conditions that hurt on
pq-devnet-3 and pq-devnet-4:

1. **The announce cap**: `ANNOUNCE_PEERS` = 6, commit `2d8a596` of ethereum/EIPs#12792. A node tells at most six
   peers its `have` per round of `ANNOUNCE_INTERVAL`, taking its peers in turn, instead of telling all of them at once.
2. **Erasure coding**: any 32 of the 64 chunks rebuild the proof (`--woof-ec`, this branch).

The devnet problem to reproduce is the one the cap was proposed for: uplink congestion on small nodes.

## What the devnets are

From `ethpandaops/pq-devnets` (`md/pq-devnet-3.md`, `md/pq-devnet-4.md`, `network-configs/devnet-3/metadata/config.yaml`,
`ansible/inventories/devnet-4/group_vars/all/traffic_control.yaml`, `terraform/devnet-2/nodes.tf`), from the shaper
they run, `ethpandaops/brakebear` (`internal/uplink/render.go`, `internal/uplink/config.go`), and from the EIP.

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
| Shaping | Brakebear, on the uplink of each host. Each direction: an HTB class at the rate of the tier, burst 131,072 bytes, over one netem queue of 1,000 packets. The latency of a tier is what it adds to a round trip: half of it, and half the jitter, on each direction. netem delays each packet on its own, so the jitter reorders packets. Supernodes have fq_codel and no netem |

## Why the testbed of REPORT.md cannot show the problem

| | REPORT.md | Needed |
|---|---|---|
| Peers per node | 4 or 9 | Well above 6, or the cap does nothing |
| Small nodes | None: every node at 50 / 100 Mbit/s | The three classes, in the devnet's proportions |
| Load | 1 committee, at most 4 aggregates per slot | Up to 16 committees per slot |
| Latency | 50 to 150 ms per node, a star | Region to region, plus the added latency of the class |
| Queues | Deep enough never to drop | The 1,000 packets of the devnet's shaper |
| Scenarios | Loss, withholders | Load. The devnets do not inject loss |

## The devnet model

**Nodes.** 20 Prysm nodes, every node peered with every other one, so 19 peers each. WOOF uses all of them and
gossipsub picks its mesh of 8, as on the devnet. 14 supernodes, 3 large, 3 small. Validators: 65 per supernode, 8
per large, 1 per small (937 of the 1,000 keys of the Kurtosis key set), which keeps the devnet's shares. A node
with its geth and validator client takes 450 MB when it starts and 570 MB at the end of a run, so 20 nodes take
12.4 GB of the 16 GB Docker VM. The VM also runs containers that are not part of this work, so its size stays as
it is: 30 nodes made it swap, and a run that swaps measures the machine. `scripts/run.sh` has layouts for 14 and
20 nodes (13 and 19 peers), and for 26 and 30 nodes, which need a VM of 20 and 24 GB.

**Load.** `x_committee_counts: [16]`. With 937 validators a slot has 29 of them, so a committee has about two
members and as many aggregators: 25 to 27 aggregates per slot are published. That is the devnet's 8-committee stage
if its four aggregators per committee all publish (32), and its 16-committee stage if suppression works there (16
to 32). Sixteen committees with so few validators need `TARGET_COMMITTEE_SIZE: 1`, which
`kurtosis/ethereum-package-committee-size.patch` adds to the generated config. One load level per run: a stage
lasts eight epochs (`config/params/pq.go:11`), too long to rotate inside a run.

**Proofs.** One machine cannot prove and merge leanVM proofs for 16 committees per slot: with real proofs 20 nodes
took 1,319% of the 1,400% of CPU there is, a merge took 20 s, and three committees in four got no aggregate. The
runs use the padded proof backend instead (`beacon-chain/core/pq/proof_padded.go`, `--pq-debug-padded-proofs`):
the XMSS signatures, verified one by one, padded with random bytes to a fixed size. With it the beacon nodes take
170% of CPU together.

**Scale.** A node has 19 peers here and about 70 on the devnet, and what a node sends in announcements grows with
its peers. So the model is the devnet shrunk by s = 19 / 70 = 0.27 in every load of a node, and in no time:

| | Devnet | Model |
|---|---|---|
| Peers of a node | About 70 | 19 |
| Proof | 200 kB | 54,272 bytes |
| Small node, down / up | 50 / 15 Mbit/s | 13.6 / 4.07 Mbit/s |
| Large node, down / up | 100 / 50 Mbit/s | 27.1 / 13.6 Mbit/s |
| Supernode | 1 Gbit/s | 271 Mbit/s |
| Queue of a direction | 1,000 packets | 271 packets |
| Burst of the shaper | 131,072 bytes | 35,572 bytes |
| Latency, jitter, timers of WOOF, slot | As they are | As they are |
| Aggregates per slot | 16 to 64 at the last two stages | 25 to 27 |

Announcements and chunks then weigh on a link what they weigh on the devnet, and a proof takes as long to cross a
link. The scale is a similarity of the loads of a link, not of the protocol. What it leaves out:

- **Requests and acknowledgements.** A proof is 64 chunks at any size, so requests and the acknowledgements of
  chunk packets weigh more here. The queue of the shaper counts packets: of the packets a small node offers its
  uplink, a third are announcements here. With 70 peers they would be a larger share. That does not make the gain
  of the cap a lower bound: a queue that overflows does not answer in proportion.
- **Peers to pull from, and the seeding.** A node asks 19 peers at once here, 70 there. The publisher pushes its
  128 chunk copies to 19 peers, 6.7 each, where 70 peers get 1.8 each, and every node here is a peer of the
  publisher. A plain proof is pulled more slowly here, so erasure coding has more to gain.
- **The Merkle branch and the packets.** A plain chunk is 848 bytes here and its branch 192: 32 branches less are
  11% of a proof here and 3% at 200 kB. A plain chunk fits one packet here and takes three there.
- **The request timeout**, which grows with the chunk: 514 and 527 ms here for plain and coded chunks, 550 and
  600 ms at full size.

The same arms also run at 14 nodes. Two scales that close do not give a trend to 70 peers: they say whether a
conclusion is stable when the scale moves. Closer to the devnet takes memory: 30 nodes need a 24 GB Docker VM, 40
nodes about 28 GB.

**The cap at this scale.** Six peers per round are a twelfth of 70 peers and a third of 19. The arms `-a6` run the
proposal as written, the arms `-a2` run it at the devnet's ratio: 2 of 19 per round, ten rounds to tell every
peer, against twelve on the devnet. At 14 nodes that is `-a1`.

**Shaping.** As Brakebear does it, in three stages per packet (`scripts/net.sh`): the uplink of the sender (HTB at
its rate over a netem queue with half the added latency and jitter of its class), the path (half the round trip
between the regions of the two nodes, table in `scripts/net.sh`), and the downlink of the receiver (as the
uplink). Each node is placed in one of the ten regions, in turn.

**No loss, no withholders** in the main runs. Both stay available as options.

## Arms

One image for every WOOF arm, so that an arm is a set of flags. Hidden flags on the beacon node:
`--woof-announce-peers` (0 keeps today's rule: every peer at once), `--woof-push-phase` and
`--woof-request-delay` (the push profile on the WAP image).

| | Announce to all peers (today) | Announce to 6 per round (the proposal as written) | Announce to 2 per round (the proposal at the devnet's ratio) |
|---|---|---|---|
| WAP, plain chunks | `A` (what devnet-4 would run) | `A-a6` | `A-a2` |
| WAP, erasure coding | `B32` | `B32-a6` | `B32-a2` |
| Pushes, plain chunks | `C` (what devnet-3 runs) | `C-a6` | `C-a2` |
| Pushes, erasure coding | `C32` | `C32-a6` | `C32-a2` |

Plus `D`, gossipsub (devnet-2), as the baseline. Then, on the WAP arms, the request limit lifted (`-w64`), since
REPORT.md found it to be the bottleneck of pulling with few peers.

Order: the six WAP arms and gossipsub, three runs each, interleaved. Then the push arms, the other scales, and the
request limit. A run takes about 12 minutes with a window of 32 slots, one epoch.

## What is measured

Per node class (small, large, supernode) and per committee (`scripts/analyze_devnet.py`):

- Time for a node to hold a verified aggregate of a committee, median, 95th and 99th percentile, and the share
  held before the next slot starts.
- Messages and bytes sent by kind (announcement, request, chunk) per slot: the `woof_*` counters, and for
  gossipsub its traffic telemetry. How many times a node tells a peer about one aggregate.
- The uplink and the downlink: bytes against the rate, packets dropped by the queue, and the time the queue takes
  to drain, sampled four times a second on the small and large nodes.
- Signers per aggregate, aggregates published per committee, proofs pulled and then ignored, request timeouts,
  block arrival, CPU.

The headline is a two by two table per profile and class: the change in each of these from the cap, from the
coding, and from both.

## Steps

0. **Build it.**
   1. Announce cap in the engine behind `--woof-announce-peers`, to the letter of the EIP: rounds
      `ANNOUNCE_INTERVAL` apart, at most six peers not yet told per round, peers in turn from a random start per
      aggregate, omitted peers not counted (`beacon-chain/p2p/woof/dissemination.go:104`,
      `beacon-chain/p2p/woof/announce_test.go:50`). With the flag at 0 the engine behaves as today.
   2. Profile flags (`--woof-push-phase`, `--woof-request-delay`), so one image serves both profiles.
   3. Padded proofs, on this branch and on a copy of `pq-devnet-2` for the gossipsub arm (worktree
      `../prysm-pq-devnet-2-padded`).
   4. Harness: node classes and validator split (`scripts/gen_args.py`), the shaper (`scripts/net.sh`), one load
      window per run and the queue sampler (`scripts/run.sh`).
   5. Analysis per committee and per class (`scripts/analyze_devnet.py`).
   6. Capacity: 20 nodes, 16 committees, healthy chain, memory and CPU headroom.
1. **Smoke runs** of `A`, `A-a6` and `A-a2`, ten slots each. Check that the small nodes congest without the cap,
   and that the cap changes the announcement counts as the rule predicts.
2. **The six WAP arms and gossipsub**, 20 nodes, three runs each.
3. **Request limit lifted** (`-w64`) on the WAP arms, and two spare requests with erasure coding (`-s2`).
4. **The same number of aggregates on every arm** (`-p`): an independent review found that the faster arms
   publish fewer aggregates, because suppression works more often, and so load the network less.
5. **How many requests per peer it takes**: 2, 4 and 8.
6. **The other scale**: the two by two on WAP at 14 nodes (`A`, `A-a1`, `B32`, `B32-a1`), and the request limit.
7. **The push arms**: `C`, `C-a2`, `C32`, `C32-a2`.
8. **What the shaper itself does**: without its jitter, and with a queue ten times as long.
9. **Second runs** of steps 3 and 5 to 7.
11. **Not every node linked**: 8 peers per node, at the rates and proofs of 19, so that only the links change.
10. **Report**: `REPORT-devnet.md`. Up to commit `c13f636a1a` it was a long report with generated tables. Since
    2026-12-13 it is a short one, written by hand: a number that moves with a new run has to be moved by hand.

## To confirm with the devnet

The model rests on these, none of which is public. Each changes a scale, not the design.

- Peers per node, by client and class (70 assumed, from Prysm's default; other clients default higher).
- Proof size by committee size (200 kB assumed).
- What was observed: which stage, which metric on the small nodes (uplink bytes by kind, drops of the shaper's
  queue, time to a verified aggregate, missed aggregates), so that arm `A` of the model can be set against it.
- Round trips between the regions (public figures assumed).

Settled since the first version: the added latency of a tier is per round trip, half each way, and the shaper's
queue is 1,000 packets per direction (both from the source of Brakebear).

## Limits known in advance

- 19 peers, not 70 or more. The scale answers that for the loads of a link, not for the three things listed
  under it.
- 937 validators, not 65,536: committees of two, so an aggregate carries two signatures and suppression has one
  later aggregator to act on, not three.
- Padded proofs: proving and verifying cost no CPU here, and on the devnet they do.
- Prysm only. Other clients may implement the cap differently where the EIP says SHOULD.
- One host: 20 beacon nodes, 20 geth and 20 validator clients share 14 cores, with headroom. A laptop: on
  battery it sleeps when idle, which freezes the VM. `scripts/run.sh` voids a run across such a stall and
  `scripts/sweep.sh` waits for AC power.

## Status

- [x] Plan written (2026-12-11).
- [x] 0.1 Announce cap behind a flag, with tests (`ceb770db1a`).
- [x] 0.2 Profile flags (`ceb770db1a`).
- [x] 0.3 Padded proofs (`4c96bcf40b`; `11a15adf25` on `pq-devnet-2-padded`).
- [x] 0.4 Harness: classes, regions, the shaper of the devnets, scale, load window, queue sampler.
- [x] 0.5 Analysis per committee and class.
- [x] 0.6 Capacity: 20 nodes with padded proofs take 250% to 450% of CPU and 12.4 GB. 30 nodes swap.
- [x] 1 Smoke runs: the small nodes congest as on the devnets (2,400 packets dropped per slot by the queue of
      their uplink, 2.8 s to hold an aggregate against 0.9 s for a supernode), and the cap cuts the announcements.
- [x] 2 WAP arms and gossipsub, 20 nodes: 21 runs. For a small node, erasure coding 49% less time to hold an
      aggregate, the cap 6% (six peers per round) and 15% (two), both 53% to 55%.
- [x] Independent review of the method and of these results (Codex, 2026-12-12): medians and drops recomputed,
      two faults of the analysis fixed, three readings corrected. In `../ec-experiment-out/review-2026-12-12/`.
- [x] 3 Request limit and spare requests, one run each. With 64 requests per peer a small node needs 72% less
      time and its uplink drops 99% fewer packets, without the cap. Erasure coding then adds 9%, and the cap
      costs 19% to 78%.
- [x] 4 The same number of aggregates on every arm: erasure coding 46% for a small node, not 49%, and the request
      limit 70%, not 72%. The gains are the transport's.
- [x] 5 Requests per peer: 21%, 39%, 57% and 72% less time for a small node at 2, 4, 8 and 64. Erasure coding with
      4 does as well as plain chunks with 64.
- [x] 6 The other scale: the same order of the levers at 14 nodes.
- [x] 7 Push arms: erasure coding 63% for a small node, the cap nothing.
- [x] 8 The shaper: 12% without its jitter, nothing from a longer queue.
- [x] 9 Second runs of the request limit arms and of the 14 nodes. Those of the push arms and of 4 and 8 requests
      per peer were dropped for time: each rests on one run.
- [x] 10 Report: `REPORT-devnet.md`, corrected after a second independent review.
- [x] 11 Not every node linked: 8 peers per node, two nodes in five peers of the publisher as on a devnet. The
      levers keep their order: 64% for 64 requests per peer, 59% for erasure coding with 4, 42% for erasure coding,
      3% for the cap.
- [x] 12 A short post, `post/README.md` with its two figures, published at the user's word as the public
      repository `satushh/woof-devnet-model`. The branch itself is not pushed.
- [x] 13 A third independent review, on whether this supports a pull request against the EIP (2026-12-12): the
      numbers of section 10 and of the post reproduce, seven sentences were corrected, and the answer is not yet,
      for either change. The report has it as "Is this enough for a pull request against the EIP?".

Not run, and named in the report as still to measure: erasure coding with 2 requests per peer, with one spare
request, and with spare requests at a higher limit, and the cap as written with a higher limit.

What would make a pull request defensible, in order: the cap as written with limits of 2, 4, 8 and 64 and a serving
side that applies the limit (the engine serves whatever it is asked for, `beacon-chain/p2p/woof/dissemination.go:88`),
with a record of what each node serves; small nodes as publishers with proofs of full size; the 8-peer comparison
at equal publication counts with more than one run. For erasure coding: the code fixed independently of the
library, test vectors, and a way for a network to switch to it.

Every sweep has ended. If that session is gone: the raw output of every finished run is under `../ec-experiment-out/` (`devnet20`,
`devnet14`, `devnet20-nojitter`, `devnet20-longqueue`), a run is finished when its `run.log` ends with `done:`, and
`scripts/analyze_devnet.py` takes only those.
