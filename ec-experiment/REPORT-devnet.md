# The announce cap and erasure coding on a model of the PQ devnets

Branch `pq-devnet-2-wap-ec`, local only. Written 2026-12-12. The plan this follows, with what the model is and
is not, is [PLAN.md](PLAN.md). The first experiment, on ten nodes of one class, is [REPORT.md](REPORT.md).

## Answer

On a 20-node model of the PQ devnets that shows their problem, where the uplink queue of a small node drops 2,400
packets per slot and a small node needs three times as long as a supernode to hold an aggregate:

| WOOF announce and pull, as devnet-4 would run it, with | Time for a small node to hold a verified aggregate, median | Packets its uplink drops per slot | Runs |
|---|---:|---:|---:|
| nothing changed | 2.85 s | 2,409 | 3 |
| the announce cap as written, six peers per round | 2.69 s (6% less) | 1,515 (37% fewer) | 3 |
| the cap at the devnet's ratio of peers, two per round | 2.42 s (15% less) | 643 (73% fewer) | 3 |
| erasure coding | 1.45 s (49% less) | 1,180 (51% fewer) | 3 |
| both | 1.29 s to 1.34 s (53% to 55% less) | 331 to 761 (68% to 86% fewer) | 3 |
| neither, and 64 requests per peer where the EIP has one | 0.81 s (72% less) | 33 (99% fewer) | 2 |
| erasure coding and four requests per peer | 0.79 s (72% less) | 88 (96% fewer) | 2 |

1. **The cap does what it was proposed for, and little beyond.** It removes a third to three quarters of the
   packets the uplink of a small node drops. The time a small node needs falls by 6% to 15%, and a supernode needs
   3% to 11% more, since it learns later who holds what. On the push profile of devnet-3 the cap gives a small
   node nothing.
2. **Erasure coding is the larger of the two**, for every class of node and on both profiles: 49% less for a small
   node on announce and pull and 63% on the push profile, 33% and 54% for a supernode. Three of the 49 points come
   from publishing fewer aggregates, the rest from the transport.
3. **The rule that neither change touches matters most.** A node may ask a peer for one chunk of an aggregate at a
   time. With that limit at 64 a small node needs 72% less time and its uplink drops 99% fewer packets, with no
   cap: the storm of small packets is made by pulling one chunk per peer and round trip. The commit that adds the
   cap keeps this rule.
4. **Erasure coding makes a small limit enough.** A coded proof with four requests per peer spreads as fast as a
   plain one with 64. Two spare requests, which only a coded proof can use, take 37% more off the time of a
   supernode.
5. **The cap and the limit belong together.** With 64 requests per peer the cap costs a small node 16% and a
   supernode 78%.
6. **Gossipsub** is the fastest for a supernode (0.12 s) and the worst for a small node: 4.8 s at the 95th
   percentile, 6.7% of its aggregates not there when the next slot starts, its uplink 87% used all slot long.

These are numbers of a model with 19 peers per node, where a devnet node has about 70. The order of the levers
held at a second scale and under two variants of the shaper. The sizes will differ on a devnet: "How far this
carries" says where and why.

## The figure

![Time for a node to hold a verified aggregate of a committee, by node class](data/devnet/announce-cap-and-erasure-coding.png)

The cap drawn is the one at the devnet's ratio, two peers per round, and a node asks a peer for one chunk at a
time, as the EIP has it, except on the yellow curve. Three runs per curve, two for the yellow one.

## What was compared

Two changes to WOOF (EIP-8529), each alone and together:

1. **The announce cap.** Commit `2d8a596` of ethereum/EIPs#12792 adds `ANNOUNCE_PEERS` = 6. A node announces in
   rounds `ANNOUNCE_INTERVAL` (50 ms) apart, and in each round tells its current `have` to at most six peers it
   has not told yet, taking its peers in turn. Today a node tells every peer at once whenever its `have` changed.
   Here it is `--woof-announce-peers` (`beacon-chain/p2p/woof/dissemination.go:104`), to the letter of the commit,
   and 0 keeps today's rule.
2. **Erasure coding.** With `--woof-ec` the 64 chunks of a proof are a Reed-Solomon code of which any 32 rebuild it
   (`beacon-chain/core/pq/proof_chunks_coding.go:106`). A chunk is twice as large, and a node stops asking once it
   holds 32.

| Arm | What it runs |
|---|---|
| `A` | WOOF announce and pull (WAP) as devnet-4 would run it: plain chunks, every peer told at once |
| `B32` | `A` with erasure coding |
| `C`, `C32` | The same two on the push profile of devnet-3: `PUSH_PHASE` 250 ms, `REQUEST_DELAY` 100 ms |
| `D` | Gossipsub, the whole proof in one message, as on devnet-2 |
| `-a6`, `-a2` | The announce cap at six and at two peers per round (`-a1` at 14 nodes) |
| `-w2` to `-w64` | A node may request 2 to 64 chunks from a peer at a time, not one (`MAX_REQUESTS_PER_PEER`) |
| `-s2` | With erasure coding, a node requests two chunks more than it still needs (`--woof-ec-request-surplus`) |
| `-p` | Every aggregator publishes, covered or not: the same number of aggregates on every arm |

**Why two caps.** Six peers per round are a twelfth of the 70 peers of a devnet node, and a third of the 19 peers
of a node here. `-a6` is the proposal as written. `-a2` is the proposal at the devnet's ratio: ten rounds to tell
every peer, against twelve there.

## The network

| | PQ devnets 3 and 4 | The model |
|---|---|---|
| Nodes | 182: 127 supernodes, 30 large, 25 small | 20: 14 supernodes, 3 large, 3 small |
| Peers of a node | Client defaults, 70 for Prysm | 19: every other node |
| Links, down / up | Small 50 / 15 Mbit/s, large 100 / 50, supernode 1,000 / 1,000 | Those times 19 / 70: 13.6 / 4.07, 27.1 / 13.6, 271 / 271 |
| Shaper | Brakebear. Per direction: an HTB class at the rate over one netem queue of 1,000 packets. 40 ms (small) and 15 ms (large) added to a round trip, with jitter that reorders packets | The same tree, with a queue of 271 packets and a burst of 35,572 bytes |
| Between nodes | Ten regions on four continents | The same ten regions, nodes placed in turn, round trips from public figures: 1 to 262 ms |
| Proofs | leanVM, about 200 kB | Padded signatures of 54,272 bytes, each signature verified |
| Validators | 65,536: 96.8% on supernodes, 2.9% on large nodes, 0.3% on small ones | 937 in the same shares: 65, 8 and 1 per node |
| Committees per slot | 1, 2, 4, 8, 16 in turn | 16, of two validators |
| Aggregates per slot | 16 to 64 at the last stage | 16 to 27 published |
| WOOF | `PUSH_PEERS` 2, `ANNOUNCE_INTERVAL` 50 ms, `MAX_REQUESTS_PER_PEER` 1, `REQUEST_TIMEOUT` 500 ms plus 16 us per byte | As they are |

**Shrunk in load, not in time.** What a node sends in announcements grows with its peers, and a node has 19 here
where it has about 70 there. So everything that loads a link is multiplied by 19 / 70: the rates, the queue and
the burst of the shaper, and the size of a proof. An announcement burst then fills a queue as it does on the
devnet, and a proof takes as long to cross a link. Delays, timers and the slot are not touched. What such a scale
leaves out is listed under "How far this carries".

**The shaper** is the one the devnets use, read from its source (`ethpandaops/brakebear`,
`internal/uplink/render.go`), in three stages per packet (`ec-experiment/scripts/net.sh:201`): the uplink of the
sender, the path between the two regions, the downlink of the receiver.

**Padded proofs.** One machine cannot prove and merge leanVM proofs for 16 committees per slot: with real proofs
the 20 beacon nodes took 1,319% of the 1,400% of CPU there is, a merge took 20 s, and three committees in four got no
aggregate. `--pq-debug-padded-proofs` (`beacon-chain/core/pq/proof_padded.go:25`) puts the signatures, verified one
by one, in place of the proof, padded to a fixed size.

## Method

- **A run** launches the network with Kurtosis, shapes it before the genesis, lets eight slots pass, and measures
  a window of 32 slots, one epoch. Every node reports its `pq.*` telemetry events to a collector. The counters of
  WOOF and the statistics of the shaper are read at both ends of the window, and the queues of the small and large
  nodes four times a second.
- **The measure.** For every committee of a slot and every node that did not publish for it: the time from the
  first publication for the committee until the node holds a verified aggregate of it, whoever published the one it
  verified first. A committee without an aggregate would count as never held: there was none.
- **Runs.** Three per arm for the six WAP arms and gossipsub, the number in each table for the others. The runs of
  a WOOF arm are 1% to 2% apart at the median of the small nodes.
- **Guards.** A run fails if the clock of the machine jumps (`ec-experiment/scripts/run.sh:244`): a laptop that
  sleeps freezes the network. The log of a run ends with the load and the swap of the Docker VM. One sweep was
  thrown away for the first reason, one layout of 30 nodes for the second.

## Results

Every time below is the time for a node to hold a verified aggregate of a committee, in seconds after the first
aggregator of the committee published: median / 95th percentile, over the (committee, node) pairs where the node
did not publish for the committee.

### 1. The model shows the problem

Arm `A` is WOOF as devnet-4 would run it. In the model a small node needs 2.85 s at the median to hold a verified
aggregate, a large node 1.21 s and a supernode 0.93 s. The uplink of a small node is half used over a slot (48%),
but not in the two seconds after the aggregates are published. There the node offers its queue six thousand
packets, most of them announcements, requests and acknowledgements of a few hundred bytes, and the queue, which
holds 271 packets, drops 42% of them in the first second and 36% in the next: 2,409 packets per slot. A large node
drops 486 and a supernode none. A small node gives up on 1,296 requests per slot after their timeout, a supernode
on 31.

| Arm | 0 s | 1 s | 2 s | 3 s | 4 s | 5 s | 6 s | 7 s | 8 s | 9 s | 10 s | 11 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 503 (0%) | 705 (0%) | 328 (0%) | 139 (0%) | 83 (0%) | 79 (0%) | 97 (0%) | 2,262 (42%) | 3,861 (36%) | 2,335 (2%) | 910 (0%) | 150 (0%) |
| WAP, plain chunks, cap of 6 (`A-a6`) | 508 (0%) | 701 (0%) | 301 (0%) | 126 (0%) | 80 (0%) | 76 (0%) | 93 (0%) | 1,510 (33%) | 3,304 (29%) | 2,294 (2%) | 713 (0%) | 116 (0%) |
| WAP, plain chunks, cap of 2 (`A-a2`) | 529 (0%) | 677 (0%) | 262 (0%) | 113 (0%) | 80 (0%) | 77 (0%) | 94 (0%) | 900 (15%) | 2,658 (18%) | 2,273 (1%) | 367 (0%) | 80 (0%) |
| WAP, erasure coding, every peer told at once (`B32`) | 552 (0%) | 674 (0%) | 304 (0%) | 127 (0%) | 80 (0%) | 76 (0%) | 97 (0%) | 2,097 (33%) | 2,859 (17%) | 737 (0%) | 89 (0%) | 76 (0%) |
| WAP, erasure coding, cap of 2 (`B32-a2`) | 550 (0%) | 703 (0%) | 316 (0%) | 128 (0%) | 83 (0%) | 81 (0%) | 96 (0%) | 1,067 (16%) | 2,449 (6%) | 384 (0%) | 79 (0%) | 77 (0%) |
| Gossipsub (`D`) | 718 (2%) | 760 (5%) | 752 (2%) | 677 (1%) | 547 (1%) | 405 (0%) | 318 (0%) | 528 (0%) | 757 (1%) | 789 (1%) | 753 (1%) | 724 (1%) |

Packets a small node offers its uplink in each second of the slot, per slot, and in brackets the share its queue
drops. Blocks come at the start of the slot, aggregates 7.2 s into it.

### 2. The cap, the coding, and both

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Small nodes without one when the next slot starts | Packets a small node's uplink drops per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 3 | 2.85 / 3.19 | 1.21 / 1.75 | 0.93 / 1.31 | 1.00 / 2.97 | 0.0% | 2,409 |
| WAP, plain chunks, cap of 6 (`A-a6`) | 3 | 2.69 / 3.04 | 1.11 / 1.51 | 0.95 / 1.24 | 1.03 / 2.79 | 0.0% | 1,515 |
| WAP, plain chunks, cap of 2 (`A-a2`) | 3 | 2.42 / 2.77 | 1.17 / 1.54 | 1.03 / 1.38 | 1.11 / 2.53 | 0.1% | 643 |
| WAP, erasure coding, every peer told at once (`B32`) | 3 | 1.45 / 1.72 | 0.88 / 1.13 | 0.62 / 1.02 | 0.82 / 1.53 | 0.0% | 1,180 |
| WAP, erasure coding, cap of 6 (`B32-a6`) | 3 | 1.34 / 1.60 | 0.88 / 1.14 | 0.54 / 1.05 | 0.78 / 1.42 | 0.1% | 761 |
| WAP, erasure coding, cap of 2 (`B32-a2`) | 3 | 1.29 / 1.51 | 0.90 / 1.22 | 0.60 / 1.11 | 0.75 / 1.36 | 0.0% | 331 |
| Gossipsub (`D`) | 3 | 1.21 / 4.82 | 0.51 / 1.68 | 0.12 / 0.35 | 0.17 / 2.28 | 6.7% | 118 |

Change against `A`:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops | Announcements a small node sends | Announcements a node sends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| The cap as written, 6 peers per round (`A-a6`) | -6% | -4% | -9% | +3% | +2% | -6% | -37% | -20% | -44% |
| The cap at the devnet's ratio, 2 peers per round (`A-a2`) | -15% | -13% | -3% | +11% | +10% | -15% | -73% | -51% | -71% |
| Erasure coding (`B32`) | -49% | -46% | -27% | -33% | -19% | -48% | -51% | -43% | -51% |
| Both, 6 peers per round (`B32-a6`) | -53% | -50% | -27% | -42% | -22% | -52% | -68% | -55% | -70% |
| Both, 2 peers per round (`B32-a2`) | -55% | -53% | -26% | -35% | -25% | -54% | -86% | -75% | -83% |

Run by run, the medians of the small nodes and of the supernodes:

| | Small nodes, run by run | Supernodes, run by run |
|---|---|---|
| WAP, plain chunks, every peer told at once (`A`) | 2.84, 2.89, 2.83 | 0.93, 0.93, 0.92 |
| WAP, plain chunks, cap of 6 (`A-a6`) | 2.72, 2.71, 2.65 | 0.95, 0.96, 0.94 |
| WAP, plain chunks, cap of 2 (`A-a2`) | 2.43, 2.41, 2.41 | 1.04, 1.02, 1.02 |
| WAP, erasure coding, every peer told at once (`B32`) | 1.47, 1.46, 1.44 | 0.59, 0.65, 0.61 |
| WAP, erasure coding, cap of 6 (`B32-a6`) | 1.34, 1.33, 1.35 | 0.53, 0.56, 0.52 |
| WAP, erasure coding, cap of 2 (`B32-a2`) | 1.29, 1.29, 1.30 | 0.61, 0.61, 0.60 |
| Gossipsub (`D`) | 1.48, 1.07, 1.08 | 0.12, 0.12, 0.11 |

**The cap.** With it a node tells a peer about an aggregate 4.6 times (six peers per round) or 2.4 times (two per
round), not 8.2. Over all nodes that is 44% and 71% fewer announcements. A small node sends 20% and 51% fewer: it
pulls slowly, its `have` keeps changing, and it has something new to tell for longer. Its queue drops 37% and 73%
fewer packets. The time to hold an aggregate follows only in part: 6% and 15% less at the median for small nodes,
9% and 3% less for large ones, and 3% and 11% more for supernodes, which learn later who holds what.

**Erasure coding.** 49% less for small nodes at the median (2.85 s to 1.45 s), 27% for large nodes and 33% for
supernodes. Over all nodes 19% less at the median and 48% less at the 95th percentile. The queue of a small node
drops half as many packets (51% fewer) although nothing changed in how nodes announce: the node sends a third of
the requests (811 per slot, not 2,558) and gives up on 348 per slot, not 1,296.

**Both.** 55% less for small nodes with two peers per round (1.29 s) and 53% with six (1.34 s). For small nodes
the two gains compound: 0.85 and 0.51 of the time alone, 0.45 together. For supernodes the cap costs 11% alone and
nothing on top of erasure coding (0.62 s and 0.60 s).

What else moves, per arm: the aggregates published, the requests a small node gives up on, and the bytes on the
topic.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Aggregates per committee | Request timeouts of a small node per slot | MB sent on the topic per aggregate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 3 | 2.85 / 3.19 | 1.21 / 1.75 | 0.93 / 1.31 | 1.00 / 2.97 | 1.68 | 1,296 | 1.84 |
| WAP, plain chunks, cap of 6 (`A-a6`) | 3 | 2.69 / 3.04 | 1.11 / 1.51 | 0.95 / 1.24 | 1.03 / 2.79 | 1.67 | 1,142 | 1.72 |
| WAP, plain chunks, cap of 2 (`A-a2`) | 3 | 2.42 / 2.77 | 1.17 / 1.54 | 1.03 / 1.38 | 1.11 / 2.53 | 1.66 | 752 | 1.61 |
| WAP, erasure coding, every peer told at once (`B32`) | 3 | 1.45 / 1.72 | 0.88 / 1.13 | 0.62 / 1.02 | 0.82 / 1.53 | 1.41 | 348 | 1.50 |
| WAP, erasure coding, cap of 6 (`B32-a6`) | 3 | 1.34 / 1.60 | 0.88 / 1.14 | 0.54 / 1.05 | 0.78 / 1.42 | 1.36 | 234 | 1.42 |
| WAP, erasure coding, cap of 2 (`B32-a2`) | 3 | 1.29 / 1.51 | 0.90 / 1.22 | 0.60 / 1.11 | 0.75 / 1.36 | 1.40 | 156 | 1.36 |
| Gossipsub (`D`) | 3 | 1.21 / 4.82 | 0.51 / 1.68 | 0.12 / 0.35 | 0.17 / 2.28 | 1.02 | n/a | 7.74 |

### 3. Where the time goes

| Arm | Class | Chunk 1 | Chunk 16 | Chunk 32 | Chunk 48 | Chunk 56 | Chunk 64 | Proof rebuilt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | Small | 93 | 425 | 1,463 | 1,973 | 2,240 | 2,857 | 2,857 |
| WAP, plain chunks, every peer told at once (`A`) | Large | 73 | 302 | 515 | 645 | 744 | 1,212 | 1,212 |
| WAP, plain chunks, every peer told at once (`A`) | Supernode | 63 | 195 | 280 | 396 | 480 | 930 | 930 |
| WAP, plain chunks, cap of 2 (`A-a2`) | Small | 92 | 542 | 1,267 | 1,708 | 1,940 | 2,417 | 2,417 |
| WAP, plain chunks, cap of 2 (`A-a2`) | Large | 72 | 360 | 540 | 657 | 723 | 1,172 | 1,172 |
| WAP, plain chunks, cap of 2 (`A-a2`) | Supernode | 63 | 288 | 403 | 508 | 591 | 1,031 | 1,031 |
| WAP, erasure coding, every peer told at once (`B32`) | Small | 97 | 579 | 1,452 |  |  |  | 1,452 |
| WAP, erasure coding, every peer told at once (`B32`) | Large | 74 | 318 | 884 |  |  |  | 885 |
| WAP, erasure coding, every peer told at once (`B32`) | Supernode | 64 | 199 | 638 |  |  |  | 639 |
| WAP, erasure coding, cap of 2 (`B32-a2`) | Small | 94 | 625 | 1,291 |  |  |  | 1,292 |
| WAP, erasure coding, cap of 2 (`B32-a2`) | Large | 73 | 384 | 900 |  |  |  | 900 |
| WAP, erasure coding, cap of 2 (`B32-a2`) | Supernode | 64 | 290 | 612 |  |  |  | 613 |

When a node holds its first, 16th, 32nd ... chunk of the first aggregate of a committee: median, in ms after the
aggregator published. A plain proof needs all 64 chunks, a coded one any 32.

A supernode holds 56 of the 64 chunks of a plain proof 0.48 s after its publication, and the last one at 0.93 s.
Within a proof the last eight chunks take 0.40 s at the median on a supernode, 0.46 s on a large node and 0.59 s on
a small one. They are not rare chunks: when a small node still misses eight, the one that will come last is
already held by all 18 other nodes that could serve it, at the median (15 of 18 for a large node, 10 for a
supernode). What the node waits for is its own requests. It asks a peer for one chunk at a time, picks the peer at
random among those that announced the chunk, whatever their speed, and stays with that request until it is served
or times out after half a second (`beacon-chain/p2p/woof/dissemination.go:157` and `:234`). The telemetry says when
a chunk arrived, not which request brought it, so this reading fits the data without being proved by it.

Erasure coding ends the pull at the 32nd chunk, which is why every class gains. It does not remove the tail. A
node asks for exactly the chunks it still needs, so the last of them hang on outstanding requests as before: a
supernode holds 16 coded chunks after 0.20 s, as soon as plain ones, and the 32nd after 0.64 s, where the 32nd
plain chunk arrives after 0.28 s. The last eight coded chunks take 0.34 s on a supernode. Section 5 lets a node
ask for more than it needs.

The cap delays the start instead: with two peers per round a supernode holds 16 chunks after 0.29 s, not 0.20 s,
and does not catch up.

### 4. The transport, or the load?

An aggregator that already holds an aggregate covering its own does not publish. Aggregates that spread faster
therefore mean fewer aggregates: 1.41 per committee with erasure coding, 1.68 without, 1.02 on gossipsub. Fewer
aggregates load every link less, so part of what looks like a faster transport is a lighter load. Two checks say
it is a small part.

**Slot by slot.** Slots differ in how many aggregates are published. In the slots where 24 to 26 were, a small
node needs 2.71 s without coding and 1.50 s with it, 45% less, against 49% over all slots. The comparison leans
against the coding: those are the lighter slots of one arm and the heavier ones of the other.

**With suppression off.** `--pq-debug-publish-covered-aggregates` makes every aggregator publish: 1.83 aggregates
per committee on every arm, and no duty ends suppressed in these runs. Erasure coding then takes 46% off the time
of a small node, 27% off a large one and 26% off a supernode, against 49%, 27% and 33% with suppression. So three
of the 49 points of a small node, and seven of the 33 of a supernode, come from the lighter load. Gossipsub keeps
its shape: 0.11 s on a supernode, 4.45 s at the 95th percentile of a small node.

| | Aggregates per slot | Small nodes, all slots | Small nodes, slots with 24 to 26 aggregates | Supernodes, all slots | Supernodes, slots with 24 to 26 aggregates |
|---|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 26.9 | 2.85 | 2.71 (39 slots) | 0.93 | 0.91 (39 slots) |
| WAP, erasure coding, every peer told at once (`B32`) | 22.6 | 1.46 | 1.50 (29 slots) | 0.62 | 0.66 (29 slots) |
| WAP, plain chunks, cap of 2 (`A-a2`) | 26.6 | 2.41 | 2.34 (37 slots) | 1.03 | 1.02 (37 slots) |
| WAP, erasure coding, cap of 2 (`B32-a2`) | 22.4 | 1.30 | 1.33 (29 slots) | 0.61 | 0.61 (29 slots) |
| Gossipsub (`D`) | 16.4 | 1.27 | none | 0.12 | none |

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Aggregates per committee | Small nodes without one when the next slot starts | Packets a small node's uplink drops per slot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks (`A-p`) | 1 | 3.00 / 3.33 | 1.26 / 1.79 | 0.93 / 1.30 | 1.00 / 3.09 | 1.83 | 0.0% | 2,591 |
| WAP, erasure coding (`B32-p`) | 1 | 1.61 / 1.93 | 0.92 / 1.19 | 0.68 / 1.02 | 0.83 / 1.68 | 1.83 | 0.0% | 1,611 |
| Gossipsub (`D-p`) | 1 | 1.15 / 4.45 | 0.45 / 1.81 | 0.11 / 0.35 | 0.17 / 2.15 | 1.83 | 4.3% | 111 |

Change against `A-p`:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| Erasure coding, every aggregator publishes (`B32-p`) | -46% | -42% | -27% | -26% | -17% | -46% | -38% |

The same holds for the request limit of section 5, which cuts the aggregates published even more (1.14 per
committee with 64 requests per peer). With suppression off, 64 requests per peer take 70% off the time of a small
node and 66% off that of a supernode, against 72% and 66% with suppression. Erasure coding with four requests per
peer takes 73% and 69% off.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Aggregates per committee | Packets a small node's uplink drops per slot | Request timeouts of a small node per slot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks (`A-p`) | 1 | 3.00 / 3.33 | 1.26 / 1.79 | 0.93 / 1.30 | 1.00 / 3.09 | 1.83 | 2,591 | 1,529 |
| Plain chunks, 64 requests per peer (`A-w64-p`) | 1 | 0.89 / 1.61 | 0.38 / 0.77 | 0.31 / 0.65 | 0.37 / 1.19 | 1.83 | 26 | 888 |
| WAP, erasure coding (`B32-p`) | 1 | 1.61 / 1.93 | 0.92 / 1.19 | 0.68 / 1.02 | 0.83 / 1.68 | 1.83 | 1,611 | 654 |
| Erasure coding, 4 requests per peer (`B32-w4-p`) | 1 | 0.82 / 1.37 | 0.41 / 0.80 | 0.29 / 0.54 | 0.36 / 0.97 | 1.83 | 107 | 184 |

Change against `A-p`:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| 64 requests per peer, every aggregator publishes (`A-w64-p`) | -70% | -51% | -70% | -66% | -63% | -61% | -99% |
| Erasure coding and 4 requests per peer, every aggregator publishes (`B32-w4-p`) | -73% | -59% | -67% | -69% | -64% | -69% | -96% |

### 5. One request per peer, and spare requests

The EIP lets a node ask a peer for one chunk of an aggregate at a time, so that a peer need not serve more
(`MAX_REQUESTS_PER_PEER` = 1), and the commit that adds the cap keeps that rule. [REPORT.md](REPORT.md) found it to
be what holds a pull back when a node has four peers. It still is with 19.

With 64 requests per peer a small node needs 0.81 s, not 2.85 s, and a supernode 0.32 s, not 0.93 s. The queue of
a small node drops 33 packets per slot, not 2,409, and nothing was capped: the storm of small packets is itself
made by pulling one chunk per peer and round trip. That takes a request per chunk, and it gives a node a new
`have` to announce after almost every chunk. A small node that may ask for 64 chunks at once sends 68% fewer
announcements. The gain grows with the limit, step by step: 21%, 39% and 57% less time for a small node at two,
four and eight requests per peer.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Packets a small node's uplink drops per slot | Request timeouts of a small node per slot | MB sent on the topic per aggregate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 3 | 2.85 / 3.19 | 1.21 / 1.75 | 0.93 / 1.31 | 1.00 / 2.97 | 2,409 | 1,296 | 1.84 |
| Plain chunks, 2 requests per peer (`A-w2`) | 1 | 2.25 / 2.80 | 1.02 / 1.41 | 0.84 / 1.14 | 0.93 / 2.44 | 1,747 | 1,484 | 1.83 |
| Plain chunks, 4 requests per peer (`A-w4`) | 1 | 1.73 / 2.43 | 0.90 / 1.30 | 0.73 / 1.04 | 0.84 / 1.92 | 1,159 | 1,193 | 1.77 |
| Plain chunks, 8 requests per peer (`A-w8`) | 1 | 1.22 / 1.76 | 0.73 / 1.03 | 0.51 / 0.96 | 0.68 / 1.40 | 612 | 552 | 1.65 |
| Plain chunks, 64 requests per peer (`A-w64`) | 2 | 0.81 / 1.29 | 0.39 / 0.81 | 0.32 / 0.70 | 0.38 / 0.97 | 33 | 348 | 1.58 |
| WAP, erasure coding, every peer told at once (`B32`) | 3 | 1.45 / 1.72 | 0.88 / 1.13 | 0.62 / 1.02 | 0.82 / 1.53 | 1,180 | 348 | 1.50 |
| Erasure coding, 4 requests per peer (`B32-w4`) | 2 | 0.79 / 1.05 | 0.41 / 0.78 | 0.29 / 0.51 | 0.37 / 0.87 | 88 | 84 | 1.38 |
| Erasure coding, 64 requests per peer (`B32-w64`) | 2 | 0.72 / 1.05 | 0.35 / 0.71 | 0.30 / 0.61 | 0.35 / 0.82 | 37 | 97 | 1.36 |

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops | Announcements a small node sends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 requests per peer (`A-w2`) | -21% | -12% | -16% | -9% | -8% | -18% | -27% | -25% |
| 4 requests per peer (`A-w4`) | -39% | -24% | -25% | -21% | -16% | -35% | -52% | -39% |
| 8 requests per peer (`A-w8`) | -57% | -45% | -40% | -45% | -33% | -53% | -75% | -50% |
| 64 requests per peer (`A-w64`) | -72% | -60% | -68% | -66% | -62% | -67% | -99% | -68% |

Change against `A`.

**Erasure coding needs a small limit only.** With four requests per peer a coded proof spreads as fast as a plain
one does with 64: 0.79 s on a small node and 0.29 s on a supernode, against 0.81 s and 0.32 s. At the same limit of
four, the coding takes 55% off the time of a small node, as it takes 49% off at a limit of one. With 64 requests
per peer there is little left for it: 11% at the median of a small node, 18% at the 95th percentile.

Change against `A-w4`, then against `A-w64`:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| Erasure coding, both with 4 requests per peer (`B32-w4`) | -55% | -57% | -54% | -61% | -56% | -55% | -92% |

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| Erasure coding, both with 64 requests per peer (`B32-w64`) | -11% | -18% | -9% | -5% | -9% | -15% | +12% |

**Spare requests.** A node that codes can ask for more chunks than it needs, and rebuild the proof from the first
32 that arrive. With two spare requests a supernode needs 0.39 s, not 0.62 s, and the median of all nodes falls
from 0.82 s to 0.52 s: the 32nd chunk reaches a supernode after 0.39 s, not 0.64 s. A small node gains 12%. The
price is 3% more bytes on the topic. A plain proof has no such option, since it needs every chunk.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Packets a small node's uplink drops per slot | Request timeouts of a small node per slot | MB sent on the topic per aggregate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, erasure coding, every peer told at once (`B32`) | 3 | 1.45 / 1.72 | 0.88 / 1.13 | 0.62 / 1.02 | 0.82 / 1.53 | 1,180 | 348 | 1.50 |
| Erasure coding, 2 spare requests (`B32-s2`) | 2 | 1.28 / 1.53 | 0.80 / 0.98 | 0.39 / 0.84 | 0.52 / 1.35 | 962 | 248 | 1.54 |
| WAP, erasure coding, cap of 2 (`B32-a2`) | 3 | 1.29 / 1.51 | 0.90 / 1.22 | 0.60 / 1.11 | 0.75 / 1.36 | 331 | 156 | 1.36 |
| Erasure coding, cap of 2, 2 spare requests (`B32-a2-s2`) | 1 | 1.25 / 1.43 | 0.65 / 0.93 | 0.49 / 0.79 | 0.58 / 1.31 | 329 | 160 | 1.43 |

**The cap depends on the limit.** With one request per peer the cap helped a small node. With 64 it costs: 16%
more time for a small node, 68% for a large one and 78% for a supernode at two peers per round, and the queue of
a small node drops more packets, 153 per slot against 33. Once a pull is no longer starved, what a node lacks is
the knowledge of who holds what, and that is what the cap holds back. With erasure coding on top the cost is
smaller, and nil for a small node at the median.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Packets a small node's uplink drops per slot | Request timeouts of a small node per slot | MB sent on the topic per aggregate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, 64 requests per peer (`A-w64`) | 2 | 0.81 / 1.29 | 0.39 / 0.81 | 0.32 / 0.70 | 0.38 / 0.97 | 33 | 348 | 1.58 |
| Plain chunks, cap of 2, 64 requests per peer (`A-a2-w64`) | 1 | 0.94 / 1.39 | 0.65 / 1.10 | 0.57 / 1.01 | 0.62 / 1.16 | 153 | 257 | 1.51 |
| Erasure coding, 64 requests per peer (`B32-w64`) | 2 | 0.72 / 1.05 | 0.35 / 0.71 | 0.30 / 0.61 | 0.35 / 0.82 | 37 | 97 | 1.36 |
| Erasure coding, cap of 2, 64 requests per peer (`B32-a2-w64`) | 1 | 0.71 / 1.17 | 0.49 / 0.90 | 0.41 / 0.82 | 0.46 / 0.95 | 125 | 60 | 1.31 |

Change against `A-w64`, then against `B32-w64`:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops | Announcements a small node sends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| The cap, 2 peers per round, both with 64 requests per peer (`A-a2-w64`) | +16% | +8% | +68% | +78% | +62% | +20% | +358% | -40% |

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops | Announcements a small node sends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| The cap, 2 peers per round, with erasure coding and 64 requests per peer (`B32-a2-w64`) | -1% | +11% | +41% | +36% | +33% | +15% | +236% | -50% |

The chunks one by one, for a small node and a supernode:

| Arm | Class | Chunk 1 | Chunk 16 | Chunk 32 | Chunk 48 | Chunk 56 | Chunk 64 | Proof rebuilt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | Small | 93 | 425 | 1,463 | 1,973 | 2,240 | 2,857 | 2,857 |
| WAP, plain chunks, every peer told at once (`A`) | Supernode | 63 | 195 | 280 | 396 | 480 | 930 | 930 |
| Plain chunks, 4 requests per peer (`A-w4`) | Small | 95 | 348 | 633 | 927 | 1,170 | 1,733 | 1,733 |
| Plain chunks, 4 requests per peer (`A-w4`) | Supernode | 65 | 163 | 244 | 306 | 378 | 759 | 759 |
| Plain chunks, 64 requests per peer (`A-w64`) | Small | 95 | 375 | 520 | 665 | 737 | 810 | 810 |
| Plain chunks, 64 requests per peer (`A-w64`) | Supernode | 64 | 197 | 264 | 292 | 305 | 320 | 320 |
| WAP, erasure coding, every peer told at once (`B32`) | Small | 97 | 579 | 1,452 |  |  |  | 1,452 |
| WAP, erasure coding, every peer told at once (`B32`) | Supernode | 64 | 199 | 638 |  |  |  | 639 |
| Erasure coding, 2 spare requests (`B32-s2`) | Small | 98 | 529 | 1,276 |  |  |  | 1,277 |
| Erasure coding, 2 spare requests (`B32-s2`) | Supernode | 65 | 200 | 389 |  |  |  | 390 |
| Erasure coding, 4 requests per peer (`B32-w4`) | Small | 102 | 487 | 785 |  |  |  | 785 |
| Erasure coding, 4 requests per peer (`B32-w4`) | Supernode | 64 | 171 | 287 |  |  |  | 288 |
| Erasure coding, 64 requests per peer (`B32-w64`) | Small | 104 | 434 | 722 |  |  |  | 722 |
| Erasure coding, 64 requests per peer (`B32-w64`) | Supernode | 64 | 242 | 304 |  |  |  | 305 |

### 6. The push profile

devnet-3 runs WOOF with pushes: for 250 ms after its first chunk of an aggregate a node pushes every chunk it gets
to two peers, and it starts to request after 100 ms. One run each.

Pushes make a supernode faster than WAP does (0.52 s against 0.93 s) and a small node slower (3.90 s against
2.85 s), for twice the bytes: 3.92 MB per aggregate against 1.84. A small node is still without an aggregate of
2.6% of the committees when the next slot starts.

Erasure coding does more here than on WAP: 63% less time for a small node (1.44 s), 59% for a large node and 54%
for a supernode (0.24 s), with nothing late. The cap does nothing for a small node on this profile, with or
without the coding, and costs a supernode 25% with plain chunks. The queue of a small node drops a third of what
it drops on WAP, 808 packets per slot, so the cap has less to relieve.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Small nodes without one when the next slot starts | Packets a small node's uplink drops per slot | MB sent on the topic per aggregate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pushes, plain chunks, every peer told at once (`C`) | 1 | 3.90 / 4.51 | 1.50 / 1.76 | 0.52 / 0.96 | 0.62 / 4.08 | 2.6% | 808 | 3.92 |
| Pushes, plain chunks, cap of 2 (`C-a2`) | 1 | 4.05 / 4.68 | 1.67 / 1.98 | 0.65 / 1.08 | 0.79 / 4.25 | 6.1% | 611 | 3.40 |
| Pushes, erasure coding, every peer told at once (`C32`) | 1 | 1.44 / 2.14 | 0.62 / 0.83 | 0.24 / 0.33 | 0.27 / 1.61 | 0.2% | 592 | 3.60 |
| Pushes, erasure coding, cap of 2 (`C32-a2`) | 1 | 1.43 / 2.02 | 0.60 / 0.84 | 0.26 / 0.37 | 0.29 / 1.59 | 0.0% | 552 | 3.33 |

Change against `C`:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops | Announcements a small node sends | Announcements a node sends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| The cap, 2 peers per round (`C-a2`) | +4% | +4% | +12% | +25% | +27% | +4% | -24% | -62% | -65% |
| Erasure coding (`C32`) | -63% | -53% | -59% | -54% | -57% | -60% | -27% | -50% | -56% |
| Both (`C32-a2`) | -63% | -55% | -60% | -50% | -53% | -61% | -32% | -85% | -86% |

### 7. Gossipsub

Gossipsub sends the whole proof to the peers of its mesh. A supernode holds an aggregate after 0.12 s, eight times
sooner than with WOOF. The price is bytes: 7.74 MB on the topic per aggregate, 143 copies of a proof where 19
nodes need one each, against 1.84 MB for `A`. A supernode can pay it. A small node cannot: its uplink is 87% used
over the whole slot, its median is 1.21 s and its 95th percentile 4.82 s, 6.7% of its aggregates are not there
when the next slot starts, and a block reaches it 1.5 s into the slot, against 0.6 s under WOOF. Fewer aggregates
are published, 1.02 per committee, because the second aggregator of a committee nearly always holds the first
aggregate in time.

WOOF does not need to lose that race by much. With erasure coding and four requests per peer it is 0.17 s behind
gossipsub on a supernode (0.29 s against 0.12 s) and far ahead on a small node, 0.79 s against 1.21 s at the
median and 1.05 s against 4.82 s at the 95th percentile, for a fifth of the bytes.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Small nodes without one when the next slot starts | Aggregates per committee | MB sent on the topic per aggregate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gossipsub (`D`) | 3 | 1.21 / 4.82 | 0.51 / 1.68 | 0.12 / 0.35 | 0.17 / 2.28 | 6.7% | 1.02 | 7.74 |
| WAP, plain chunks, every peer told at once (`A`) | 3 | 2.85 / 3.19 | 1.21 / 1.75 | 0.93 / 1.31 | 1.00 / 2.97 | 0.0% | 1.68 | 1.84 |
| WAP, erasure coding, cap of 2 (`B32-a2`) | 3 | 1.29 / 1.51 | 0.90 / 1.22 | 0.60 / 1.11 | 0.75 / 1.36 | 0.0% | 1.40 | 1.36 |
| Plain chunks, 64 requests per peer (`A-w64`) | 2 | 0.81 / 1.29 | 0.39 / 0.81 | 0.32 / 0.70 | 0.38 / 0.97 | 0.0% | 1.14 | 1.58 |
| Erasure coding, 4 requests per peer (`B32-w4`) | 2 | 0.79 / 1.05 | 0.41 / 0.78 | 0.29 / 0.51 | 0.37 / 0.87 | 0.1% | 1.04 | 1.38 |

### 8. Another scale: 14 nodes

The same arms on 14 nodes: 13 peers each, two small and two large nodes, every load times 13 / 70 (proofs of
37,120 bytes, queues of 186 packets), and the cap at one peer per round. One run each.

The three levers come in the same order. 64 requests per peer take 67% off the time of a small node (72% at 20
nodes), erasure coding 48% (49%), the cap 6% (15%). What erasure coding gives a small node does not move with the
scale. The cap moves the way its purpose suggests: it gives a small node less with 13 peers than with 19, and it
costs a supernode more, 21% against 11%. Two scales this close are no trend to 70 peers. They say that none of the
conclusions is an accident of 20 nodes.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Small nodes without one when the next slot starts | Packets a small node's uplink drops per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 1 | 2.88 / 3.25 | 1.45 / 1.97 | 0.89 / 1.44 | 1.01 / 3.00 | 0.0% | 1,704 |
| WAP, plain chunks, cap of 1 (`A-a1`) | 1 | 2.70 / 3.13 | 1.48 / 2.02 | 1.08 / 1.45 | 1.20 / 2.86 | 0.0% | 488 |
| WAP, erasure coding, every peer told at once (`B32`) | 1 | 1.49 / 1.72 | 0.95 / 1.26 | 0.43 / 0.98 | 0.72 / 1.56 | 0.0% | 607 |
| WAP, erasure coding, cap of 1 (`B32-a1`) | 1 | 1.39 / 1.61 | 1.03 / 1.41 | 0.59 / 1.14 | 0.73 / 1.48 | 0.0% | 159 |
| Plain chunks, 64 requests per peer (`A-w64`) | 1 | 0.95 / 1.48 | 0.47 / 0.85 | 0.23 / 0.60 | 0.35 / 1.11 | 0.0% | 44 |
| Erasure coding, 64 requests per peer (`B32-w64`) | 1 | 0.81 / 1.10 | 0.41 / 0.80 | 0.21 / 0.49 | 0.29 / 0.89 | 0.0% | 48 |

Change against `A` at 14 nodes:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops | Announcements a small node sends | Announcements a node sends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| The cap at the devnet's ratio, 1 peer per round (`A-a1`) | -6% | -4% | +2% | +21% | +19% | -5% | -71% | -51% | -72% |
| Erasure coding (`B32`) | -48% | -47% | -35% | -52% | -29% | -48% | -64% | -43% | -56% |
| Both (`B32-a1`) | -52% | -50% | -29% | -34% | -27% | -51% | -91% | -77% | -84% |

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| 64 requests per peer (`A-w64`) | -67% | -54% | -68% | -74% | -66% | -63% | -97% |
| Erasure coding, 64 requests per peer (`B32-w64`) | -72% | -66% | -72% | -76% | -71% | -70% | -97% |

The same changes at 20 nodes:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops | Announcements a small node sends | Announcements a node sends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| The cap at the devnet's ratio, 2 peers per round (`A-a2`) | -15% | -13% | -3% | +11% | +10% | -15% | -73% | -51% | -71% |
| Erasure coding (`B32`) | -49% | -46% | -27% | -33% | -19% | -48% | -51% | -43% | -51% |
| Both (`B32-a2`) | -55% | -53% | -26% | -35% | -25% | -54% | -86% | -75% | -83% |

### 9. What the shaper itself does

Two variants of the shaper, on `A` and `B32`, one run each, tell how much of the problem is the shaper's own
making. Not much.

**Without the jitter.** The shaper of the devnets delays each packet of a small or large node by a random time,
which reorders packets, and QUIC resends packets it takes for lost. Without it a small node needs 12% less time
with plain chunks (2.51 s against 2.85 s) and 10% less with coded ones, and its queue drops a third fewer packets.

**With a queue ten times as long.** The queue of a small node drops 84% fewer packets with plain chunks and none
with coded ones, and the node is no faster with plain chunks: 3.06 s against 2.85 s. Packets that were dropped now
wait, the backlog takes up to 0.7 s to drain, and more requests time out, 1,432 per slot against 1,296. The
congestion is in what a small node has to send in those two seconds, not in the length of the queue.

Erasure coding takes 48% and 56% off the time of a small node in the two variants. Its gain does not rest on the
shaper.

Without the jitter, which reorders packets:

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Small nodes without one when the next slot starts | Packets a small node's uplink drops per slot | Request timeouts of a small node per slot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 1 | 2.51 / 2.80 | 1.11 / 1.58 | 0.91 / 1.19 | 0.98 / 2.59 | 0.0% | 1,577 | 1,017 |
| WAP, erasure coding, every peer told at once (`B32`) | 1 | 1.31 / 1.53 | 0.85 / 1.07 | 0.55 / 1.00 | 0.80 / 1.38 | 0.0% | 871 | 234 |

With a queue ten times as long, 2,714 packets:

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Small nodes without one when the next slot starts | Packets a small node's uplink drops per slot | Request timeouts of a small node per slot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 1 | 3.06 / 3.68 | 1.09 / 1.47 | 0.85 / 1.21 | 0.96 / 3.23 | 0.0% | 383 | 1,432 |
| WAP, erasure coding, every peer told at once (`B32`) | 1 | 1.35 / 1.62 | 0.82 / 1.08 | 0.49 / 0.99 | 0.63 / 1.44 | 0.0% | 0 | 250 |

## How far this carries

These are numbers of the model. What should carry to the devnets is what each change does and why. The sizes
should not be quoted for a devnet.

- **19 peers, not 70.** The scale answers that for the load of a link, not for the rest. The publisher pushes its
  128 chunk copies to its peers: 6.7 per peer here, 1.8 at 70 peers, and here every node is a peer of the
  publisher. A node can ask 19 peers at once, not 70. Both make the pull of a plain proof slower here than there,
  so erasure coding has more to gain here.
- **What does not shrink.** A proof is 64 chunks at any size, so requests, their acknowledgements and the Merkle
  branch of a chunk weigh more here. A coded proof arrives with 32 branches where a plain one needs 64: that saves
  11% of the bytes of a proof here and 3% at 200 kB. A plain chunk fits one packet here and takes three there, and
  the queue of the shaper counts packets. The request timeout grows with the chunk: 514 ms and 527 ms here for
  plain and coded chunks, 550 ms and 600 ms at full size.
- **The cap, in particular.** Announcements are a third of the packets a small node offers its uplink in the model
  (3,653 of 11,456 per slot) and would be a larger share with 70 peers. That does not make the measured gain a
  lower bound: a queue that overflows does not answer in proportion, and the model may sit closer to that edge
  than a devnet node, or further.
- **The request limit, in particular.** Every node here is a peer of the publisher, so with 64 requests per peer a
  node can take a whole proof from the publisher in one round trip. On a devnet two nodes in five are peers of the
  publisher. The first experiment had four peers per node and several hops, and found the limit to cost as much.
- **Validators.** Committees of two: an aggregate carries two signatures, and suppression has one later aggregator
  to act on, not three.
- **Padded proofs.** Proving, merging and verifying cost nothing here. On a devnet they share the CPU with the
  network.
- **One client, one machine.** Prysm only. The execution clients and what else shares an uplink on a devnet host
  are not shaped here. The round trips between regions are public figures.
- **Statistics.** Three runs of 32 slots for the two by two and gossipsub, one or two for the rest. The runs of a
  WOOF arm are 1% to 2% apart for small nodes, so a difference of 10% is solid and one of 4% is not. Gossipsub
  varies more: 1.48, 1.07 and 1.08 s. The pairs of a slot share its burst: they are not independent samples.

## What to do

1. **Take the cap on the announce and pull branch.** It is small, it does what it claims, and nothing here speaks
   against it while a node may ask a peer for one chunk at a time. Expect the uplinks of small nodes to drop far
   fewer packets. Expect the times to move by a few percent, down for small nodes and up for supernodes. For the
   push branch this model gives no reason.
2. **Reopen `MAX_REQUESTS_PER_PEER`.** The commit closes that question, and in both experiments it is the lever
   with the largest effect. Eight requests per peer already take 57% off the time of a small node and three
   quarters off what its uplink drops. No message changes, but every client has to serve as many.
3. **Put erasure coding on the list for devnet-5**, with two to four requests per peer and one or two spare
   requests. It changes the root an aggregator signs, so every client needs it. It is what lets the limit stay
   small, and a small limit is what the EIP wants: a bound on what a peer has to serve.
4. **Decide the cap and the limit together.** If the limit goes up, measure the cap again: it then costs more than
   it gives.
5. **Ask for one sentence in the EIP**: whether a `have` sent with a request counts against `ANNOUNCE_PEERS`.
6. **Measure on a devnet** what "To confirm on a devnet" lists, before quoting any size from this report.

## Independent review

Codex (gpt-6-astra) reviewed the method and the first results on 2026-12-12, read-only, in a copy of the branch:
prompt, answer and materials are in `../ec-experiment-out/review-2026-12-12/`.

It recomputed the medians of the small nodes for `A`, `A-a2` and `B32` from the raw telemetry of two runs with its
own parser and found the same values, and the same 73% for the drops. It found the three stages of the shaper
valid, the queue of 1,000 packets right for the tiers of the devnets, and the rotation of the cap faithful to the
commit of the EIP.

It found two faults of the analysis, both fixed: runs that had not finished were taken in, and the gossipsub
traffic was not read because of an image tag. Neither touched a number above.

It challenged three readings, and all three are taken up above: the size of the erasure coding gain does not carry
to 70 peers, the gain of the cap is not shown to be a lower bound, and part of the erasure coding gain is the lower
number of aggregates (section 4). It also showed that "one round trip at a time" was not the right account of the
tail of section 3: the last chunks are held by nearly every node while a node waits for them.

Two things it asked for cannot be done here: a trace of a small node of a devnet to calibrate the model against,
and the same comparison with 70 peers and proofs at full size.

## To confirm on a devnet

- On a small node, the packets its Brakebear queue drops per slot, by second of the slot. Brakebear exports them.
  The model, at 0.27 of the size, says 2,400 per slot, nearly all in the two seconds after 7.2 s.
- The time to hold a verified aggregate per node class, from the `pq.aggregate_received` and
  `pq.aggregate_processed` events. The model says three times longer on a small node than on a supernode.
- Peers per node by client, and the size of a proof by committee size: the two numbers the scale rests on.
- Which clients share the uplink of a host, and what else crosses it.
- Whether a `have` sent with a request counts against `ANNOUNCE_PEERS`. Here it does not
  (`beacon-chain/p2p/woof/dissemination.go:293`), and the text of the EIP does not say.

## Reproducing

[README.md](README.md), section "The devnet model". In short, on AC power:

```sh
export PKG=/tmp/ethereum-package-devnet MODEL=devnet WINDOW=32
export OUT=$PWD/../ec-experiment-out/devnet20
RUNS=3 ec-experiment/scripts/sweep.sh A A-a6 A-a2 B32 B32-a6 B32-a2 D
uv run --with matplotlib python3 ec-experiment/scripts/analyze_devnet.py "$OUT" ec-experiment/data/devnet --figure
```

## Files

| Path | What it is |
|---|---|
| `data/devnet/summary.md` | Every table of the analysis at 20 nodes, by node class |
| `data/devnet/held.csv`, `nodes.csv`, `committees.csv`, `uplink.csv` | The distributions and the counters behind them |
| `data/devnet/announce-cap-and-erasure-coding.png` | The figure |
| `data/devnet-14/`, `data/devnet-nojitter/`, `data/devnet-longqueue/` | The same for the other scale and the two shaper variants |
| `../ec-experiment-out/` | Raw output of every run: telemetry, counters, queue samples, logs. Not committed |
