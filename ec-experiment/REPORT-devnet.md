# The announce cap and erasure coding on a model of the PQ devnets

Branch `pq-devnet-2-wap-ec`. Written 2026-12-12, sections 11 and 12 added 2026-12-13. The plan this follows, with what the model is and
is not, is [PLAN.md](PLAN.md). The first experiment, on ten nodes of one class, is [REPORT.md](REPORT.md).

## Answer

On a 20-node model of the PQ devnets that shows their problem, where the uplink queue of a small node drops 2,400
packets per slot and a small node needs three times as long as a supernode to hold an aggregate:

| WOOF announce and pull, as devnet-4 would run it, with | Time for a small node to hold a verified aggregate, median | Packets its uplink drops per slot | Runs |
|---|---:|---:|---:|
| nothing changed | 2.85 s | 2,409 | 3 |
| the announce cap as written, six peers per round | 2.69 s (6% less) | 1,515 (37% fewer) | 3 |
| the cap close to the devnet's ratio of peers, two per round | 2.42 s (15% less) | 643 (73% fewer) | 3 |
| erasure coding | 1.45 s (49% less) | 1,180 (51% fewer) | 3 |
| both | 1.29 s to 1.34 s (53% to 55% less) | 331 to 761 (68% to 86% fewer) | 3 |
| neither, and 64 requests per peer where the EIP has one | 0.81 s (72% less) | 33 (99% fewer) | 2 |
| erasure coding and four requests per peer | 0.79 s (72% less) | 88 (96% fewer) | 2 |
| the cap as written and eight requests per peer | 1.22 s (57% less) | 453 (81% fewer) | 1 |
| the cap as written, erasure coding and four requests per peer | 0.84 s (71% less) | 199 (92% fewer) | 1 |

A median is over the pairs of every run of an arm. A percentage compares two such medians: the runs are not paired.

1. **The cap does what it was proposed for, and little beyond.** With one request per peer, as the EIP has it, it
   removes a third to three quarters of the packets the uplink of a small node drops. The time a small node needs
   falls by 6% to 15%, and by 3% where a node has 8 peers. A supernode needs 3% to 11% more, which fits its
   learning later who holds what. On the push profile of devnet-3 the cap does not shorten the time of a small
   node.
2. **Erasure coding is the larger of the two**, for every class of node and on both profiles: 49% less for a small
   node on announce and pull and 63% on the push profile, 33% and 54% for a supernode. The gain holds when every
   arm is made to publish the same number of aggregates: 46% for a small node.
3. **The rule that neither change touches moves the most.** A node may ask a peer for one chunk of an aggregate at a
   time. With that limit at 64 and nothing else changed, a small node needs 72% less time and its uplink drops 99%
   fewer packets. The commit that adds the cap keeps the limit at one. With a large limit this engine asks one
   peer for many chunks in one message, and where every node is linked that peer can be the publisher itself. A
   large effect does not need that: with 8 peers per node, so that two nodes in five are peers of the publisher as
   on a devnet, the limit at 64 still takes 64% off. What the runs do not measure is the other side of the rule:
   the limit bounds what a node has to serve, and this engine serves whatever it is asked for.
4. **With erasure coding a limit of four did as well as 64 did with plain chunks** where every node is linked, and
   less well with 8 peers per node: 59% against 64%, 1.13 s against 0.99 s. At one request per peer, two spare
   requests, which only a coded proof can use, took a supernode from 0.62 s to 0.39 s.
5. **The cap and the limit have to be judged together.** With plain chunks and 64 requests per peer, the cap at two
   peers per round cost a small node 16% and a supernode 78%. The cap as written, six per round, cost them 3% and
   22% there, and nothing at eight requests per peer or fewer (section 11).
6. **Gossipsub** is the fastest for a supernode (0.12 s) and has the worst tail for a small node: 4.8 s at the 95th
   percentile, 6.7% of its aggregates not there when the next slot starts, its uplink 87% used on average.
7. **With the cap as the EIP now has it, the limit still moves the most.** Two, four, eight and 64 requests per
   peer take 21%, 41%, 55% and 69% off the time of a small node against the cap alone, one run each (section 11).
8. **A simulator of the same rules gives the same order at the size of a devnet**, 182 nodes with 70 peers, with
   smaller sizes, and shows what the cap is for: of the cap, the coding and eight requests per peer it is the one
   that keeps the uplink of a small node near what the shaper holds (section 12).

These are numbers of a model with 19 peers per node, every node linked to every other, where a devnet node has
about 70 peers among 182 nodes. A second scale of 14 nodes, and a network where each node has 8 peers, gave the
same order of the three levers for a small node, and the gain of erasure coding survived two changes to the
shaper. The sizes will differ on a devnet: "How far this carries" says where and why. It is not yet enough to put
a value for the limit, or a text for erasure coding, to the EIP: "Is this enough for a pull request against the
EIP?" says what is missing.

## The figure

![Time for a node to hold a verified aggregate of a committee, by node class](data/devnet/announce-cap-and-erasure-coding.png)

The cap drawn is the one close to the devnet's ratio, two peers per round. On the blue and orange curves a node
asks a peer for one chunk at a time, as the EIP has it. Plain chunks with 64 requests per peer are not drawn: they
lie close to the yellow curve (section 5). Three runs per curve, two for the yellow one. The line of the next slot
is where it starts after the median publication.

## What was compared

Two changes to WOOF (EIP-8529), each alone and together:

1. **The announce cap.** Commit `2d8a596` of ethereum/EIPs#12792 adds `ANNOUNCE_PEERS` = 6. A node announces in
   rounds `ANNOUNCE_INTERVAL` (50 ms) apart, and in each round tells its current `have` to at most six peers it
   has not told yet, taking its peers in turn. Today a node tells every peer at once whenever its `have` changed.
   Here it is `--woof-announce-peers` (`beacon-chain/p2p/woof/dissemination.go:104`), and 0 keeps today's rule.
   It follows the commit, with two things to know: a `have` that travels with a request is not counted against
   the six, which the text leaves open, and the engine acts every 10 ms, so a round can come up to 10 ms late.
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
of a node here. `-a6` is the proposal as written. `-a2` is the proposal close to the devnet's ratio: 10.5% of the
peers per round where six of 70 are 8.6%, ten rounds to tell every peer against twelve.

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
where it has about 70 there. So the rates, the queue and the burst of the shaper, and the size of a proof are all
multiplied by 19 / 70. The aim is that an announcement burst weighs on a queue about as it does on the devnet, and
that a proof takes as long to cross a link. Delays, timers and the slot are not touched. It is an approximation:
what it leaves out is listed under "How far this carries".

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
  verified first. Medians and percentiles are over the pairs where the node came to hold one. The pairs where it
  did not, or not before the next slot, have their own column. Under WOOF no node missed an aggregate that was
  published: the pairs without one are those of five committees, of some 20,000, for which nothing was published.
  Late pairs occur on the push profile with plain chunks and on gossipsub.
- **Runs.** Three per arm for the six WAP arms and gossipsub, the number in each table for the others. The runs of
  a WOOF arm with three runs are 1% to 3% apart at the median of the small nodes, and the two runs of `A-w64` are
  6% apart. A percentage in a table compares the medians of two arms over all their runs. The runs are not
  paired, and the numbers of runs differ.
- **Counting.** Announcements, requests and chunks are messages as the engine counts them. Packets are counted by
  the kernel at the queue of the shaper. The megabytes on the topic are the bytes of those messages over all
  nodes, not bytes on a wire. The three are not parts of one whole.
- **Guards.** A run fails if the clock of the machine jumps (`ec-experiment/scripts/run.sh:244`): a laptop that
  sleeps freezes the network. The log of a run ends with the load and the swap of the Docker VM. One sweep was
  thrown away for the first reason, one layout of 30 nodes for the second.

## Results

Every time below is the time for a node to hold a verified aggregate of a committee, in seconds after the first
aggregator of the committee published: median / 95th percentile, over the (committee, node) pairs where the node
did not publish for the committee and came to hold one.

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
drops. Blocks come at the start of the slot, aggregates 7.2 s into it. The samples carry whole seconds, so a
second is approximate, and the 32 slots they cover start a few seconds after those of the times.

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

**The cap.** With it a node sends a peer 4.6 announcements about an aggregate (six peers per round) or 2.4 (two per
round), not 8.2, requests not counted, which also carry a `have`. Over all nodes that is 44% and 71% fewer
announcements. A small node sends 20% and 51% fewer: it pulls slowly, its `have` keeps changing, and it has
something new to tell for longer. Its queue drops 37% and 73% fewer packets. The time to hold an aggregate follows
only in part: 6% and 15% less at the median for small nodes, 9% and 3% less for large ones, and 3% and 11% more
for supernodes, which fits their learning later who holds what.

**Erasure coding.** 49% less for small nodes at the median (2.85 s to 1.45 s), 27% for large nodes and 33% for
supernodes. Over all nodes 19% less at the median and 48% less at the 95th percentile. The queue of a small node
drops half as many packets (51% fewer) although no cap was set: the node sends a third of the requests (811 per
slot, not 2,558) and gives up on 348 per slot, not 1,296.

**Both.** 55% less for small nodes with two peers per round (1.29 s) and 53% with six (1.34 s). For supernodes the
cap costs 11% alone and nothing on top of erasure coding (0.62 s and 0.60 s) at this scale. Section 8 has a scale
where it does cost.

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
already held by all 18 other nodes besides the publisher, at the median (15 of 18 for a large node, 10 for a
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
aggregates load every link less, so part of what looks like a faster transport could be a lighter load. Two checks
say the gain of erasure coding is still there at the same load.

**Slot by slot.** Slots differ in how many aggregates are published. In the slots where 24 to 26 were, a small
node needs 2.69 s without coding and 1.50 s with it, 44% less, against 49% over all slots. The comparison leans
against the coding: those are the lighter slots of one arm and the heavier ones of the other.

**With suppression off.** `--pq-debug-publish-covered-aggregates` makes every aggregator publish: 937 aggregates
in each of these runs, 1.83 per committee, and no duty ends suppressed. Erasure coding then takes 46% off the time
of a small node, 27% off a large one and 26% off a supernode. With suppression it was 49%, 27% and 33%. The runs
are separate ones, so the two sets of figures say that the gain persists, not how many points of it suppression
adds. Gossipsub keeps its shape: 0.11 s on a supernode, 4.45 s at the 95th percentile of a small node. In that
gossipsub run nine nodes had lost peers by its end, the two small ones most: 14 of 19.

| | Aggregates per slot | Small nodes, all slots | Small nodes, slots with 24 to 26 aggregates | Supernodes, all slots | Supernodes, slots with 24 to 26 aggregates |
|---|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 26.9 | 2.85 | 2.69 (39 slots) | 0.93 | 0.91 (39 slots) |
| WAP, erasure coding, every peer told at once (`B32`) | 22.6 | 1.45 | 1.50 (29 slots) | 0.62 | 0.66 (29 slots) |
| WAP, plain chunks, cap of 2 (`A-a2`) | 26.6 | 2.42 | 2.33 (37 slots) | 1.03 | 1.02 (37 slots) |
| WAP, erasure coding, cap of 2 (`B32-a2`) | 22.4 | 1.29 | 1.32 (29 slots) | 0.60 | 0.60 (29 slots) |
| Gossipsub (`D`) | 16.4 | 1.21 | none | 0.12 | none |

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Aggregates per committee | Small nodes without one when the next slot starts | Packets a small node's uplink drops per slot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks (`A-p`) | 1 | 3.00 / 3.33 | 1.26 / 1.79 | 0.93 / 1.30 | 1.00 / 3.09 | 1.83 | 0.0% | 2,591 |
| WAP, erasure coding (`B32-p`) | 1 | 1.61 / 1.93 | 0.92 / 1.19 | 0.68 / 1.02 | 0.83 / 1.68 | 1.83 | 0.0% | 1,611 |
| Gossipsub (`D-p`) | 1 | 1.15 / 4.45 | 0.45 / 1.81 | 0.11 / 0.35 | 0.17 / 2.15 | 1.83 | 4.3% | 111 |

Change against `A-p`:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| Erasure coding, every aggregator publishes (`B32-p`) | -46% | -42% | -27% | -26% | -17% | -46% | -38% |

The same check for the request limit of section 5, which cuts the aggregates published even more (1.14 per
committee with 64 requests per peer). With suppression off, 64 requests per peer take 70% off the time of a small
node and 66% off that of a supernode, where it was 72% and 66% with suppression. Erasure coding with four requests
per peer takes 73% and 69% off.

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
be what holds a pull back when a node has four peers. With 19 it still weighs more than anything else measured
here.

**What the flag does in this engine.** The limit counts the chunks of one aggregate a node has outstanding at one
peer. A node orders its missing chunks, rarest first, shuffles the peers that announced any of them, and gives
each chunk to the first peer of that list that announced it and has room (`beacon-chain/p2p/woof/dissemination.go:157`
and `:234`). All the chunks asked of a peer go in one message. With a limit of 64 the first peer that holds
everything gets asked for everything, and right after a publication that can be the publisher. The serving side
sends whatever is requested and does not check the limit (`beacon-chain/p2p/woof/dissemination.go:88`), so the part
of the EIP that lets a peer ignore requests beyond it was not exercised: every node ran the same value.

With 64 requests per peer a small node needs 0.81 s, not 2.85 s, and a supernode 0.32 s, not 0.93 s. The queue of
a small node drops 33 packets per slot, not 2,409, and nothing was capped. A reading that fits: pulling one chunk
per peer and round trip takes a request per chunk and gives a node a new `have` to announce after almost every
chunk, and a small node with a limit of 64 sends 106 requests per slot, not 2,558, and 68% fewer announcements.
The runs do not separate that from the other things the flag changes: who serves, and how many aggregates are
published. The gain grows with the limit, step by step: 21%, 39% and 57% less time for a small node at two, four
and eight requests per peer.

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

**With erasure coding a small limit did as well.** With four requests per peer a coded proof spread as fast as a
plain one did with 64: 0.79 s on a small node and 0.29 s on a supernode, against 0.81 s and 0.32 s. At the same
limit of four, the coding takes 55% off the time of a small node, as it takes 49% off at a limit of one. With 64
requests per peer there is little left for it: 11% at the median of a small node, 18% at the 95th percentile.

Change against `A-w4`, then against `A-w64`:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| Erasure coding, both with 4 requests per peer (`B32-w4`) | -55% | -57% | -54% | -61% | -56% | -55% | -92% |

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| Erasure coding, both with 64 requests per peer (`B32-w64`) | -11% | -18% | -9% | -5% | -9% | -15% | +12% |

**Spare requests**, at one request per peer. A node that codes can ask for more chunks than it needs, and rebuild
the proof from the first 32 that arrive. With two spare requests a supernode needs 0.39 s, not 0.62 s, and the
median of all nodes falls from 0.82 s to 0.52 s: the 32nd chunk reaches a supernode after 0.39 s, not 0.64 s. A
small node gains 12%. An aggregate costs 3% more bytes on the topic. Fewer aggregates are published, so a slot
costs 14% fewer. A plain proof has no such option, since it needs every chunk.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Packets a small node's uplink drops per slot | Request timeouts of a small node per slot | MB sent on the topic per aggregate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, erasure coding, every peer told at once (`B32`) | 3 | 1.45 / 1.72 | 0.88 / 1.13 | 0.62 / 1.02 | 0.82 / 1.53 | 1,180 | 348 | 1.50 |
| Erasure coding, 2 spare requests (`B32-s2`) | 2 | 1.28 / 1.53 | 0.80 / 0.98 | 0.39 / 0.84 | 0.52 / 1.35 | 962 | 248 | 1.54 |
| WAP, erasure coding, cap of 2 (`B32-a2`) | 3 | 1.29 / 1.51 | 0.90 / 1.22 | 0.60 / 1.11 | 0.75 / 1.36 | 331 | 156 | 1.36 |
| Erasure coding, cap of 2, 2 spare requests (`B32-a2-s2`) | 1 | 1.25 / 1.43 | 0.65 / 0.93 | 0.49 / 0.79 | 0.58 / 1.31 | 329 | 160 | 1.43 |

**The cap depends on the limit.** With one request per peer the cap helped a small node. With 64 requests per peer
and plain chunks, the cap at two peers per round cost: 16% more time for a small node, 68% for a large one and 78%
for a supernode, and the queue of a small node dropped more packets, 153 per slot against 33. That is one run
against two, and the capped run also published more aggregates, 1.37 per committee against 1.14. A reading that
fits: once a pull is no longer starved, what a node lacks is the knowledge of who holds what, and that is what the
cap holds back. With erasure coding on top the cost was smaller, and nil for a small node at the median. The cap
as written, six peers per round, was run with a higher limit afterwards: section 11.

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

**What a large limit asks of the publisher.** A node with a large limit asks the first peer it finds for every
chunk that peer announced (`beacon-chain/p2p/woof/dissemination.go:234`), and right after a publication that peer
is often the publisher. The time for the other nodes to hold the first aggregate of a committee, by the class of
the node that published it, median:

| | Published by a supernode | by a large node | by a small node | Committees: supernode / large / small |
|---|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 1.00 | 1.09 | 1.50 | 1484 / 46 / 6 |
| Plain chunks, 4 requests per peer (`A-w4`) | 0.83 | 0.95 | 1.16 | 500 / 9 / 3 |
| Plain chunks, 8 requests per peer (`A-w8`) | 0.63 | 0.79 | 2.03 | 498 / 13 / 1 |
| Plain chunks, 64 requests per peer (`A-w64`) | 0.36 | 0.78 | 1.13 | 993 / 26 / 5 |
| WAP, erasure coding, every peer told at once (`B32`) | 0.82 | 0.73 | 0.87 | 1499 / 30 / 7 |
| Erasure coding, 4 requests per peer (`B32-w4`) | 0.36 | 0.49 | 0.64 | 993 / 29 / 1 |
| Erasure coding, 64 requests per peer (`B32-w64`) | 0.34 | 0.50 | 0.74 | 986 / 34 / 4 |
| Gossipsub (`D`) | 0.17 | 0.43 | 0.97 | 1498 / 34 / 4 |

With 64 requests per peer an aggregate that a supernode published spreads in 0.36 s and one that a large node
published in 0.78 s: twice as long, where it is a tenth longer with one request per peer. With erasure coding and
four requests per peer the gap is smaller, 0.36 s and 0.49 s. Small nodes publish too rarely here to say more than
that their aggregates are the slowest in every arm. This is what the limit of the EIP protects, and the model
shows it mildly: a publisher has 19 peers to serve here and 70 on a devnet.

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
for a supernode (0.24 s), and every aggregate that was published arrived before the next slot (one committee had
none). The cap does not shorten the time of a small node on this profile, with or without the coding. Its queue
drops 24% fewer packets, and with plain chunks more of its aggregates miss the next slot, 6.1% against 2.6%, and
a supernode needs 25% more time. The queue of a small node drops a third of what it drops on WAP, 808 packets per
slot, so the cap has less to relieve.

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
sooner than with WOOF. The price is bytes: 7.74 MB on the topic per aggregate, 136 copies of each aggregate where
19 nodes need one each, against 1.84 MB for `A`. A supernode can pay it. A small node cannot. Its median, 1.21 s,
is better than under WOOF with one request per peer, but its uplink is 87% used on average over the slot, its 95th
percentile is 4.82 s, 6.7% of its aggregates are not there when the next slot starts, and it finishes applying a
block 1.4 s into the slot, against 0.6 s under WOOF. Fewer aggregates are published, 1.02 per committee, because
the second aggregator of a committee nearly always holds the first aggregate in time.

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

The same arms on 14 nodes: 13 peers each, all linked again, two small and two large nodes, every load times
13 / 70 (proofs of 37,120 bytes, queues of 186 packets), and the cap at one peer per round. Two runs for the two
by two, one for the request limit.

For a small node the three levers come in the same order. 64 requests per peer take 67% off its time (72% at 20
nodes), erasure coding 48% (49%), the cap 7% (15%). What erasure coding gives a small node does not move with the
scale. The cap gives a small node less with 13 peers than with 19, and it costs a supernode more, 21% against 11%.

Not everything holds. On top of erasure coding the cap costs a supernode nothing at 20 nodes and 38% at 14 (0.43 s
to 0.59 s). And the two scales are close, both fully linked: they are no trend to 70 peers. What full linking does to the
request limit is in section 10.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Small nodes without one when the next slot starts | Packets a small node's uplink drops per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 2 | 2.88 / 3.33 | 1.45 / 1.90 | 0.89 / 1.45 | 1.00 / 3.01 | 0.0% | 1,706 |
| WAP, plain chunks, cap of 1 (`A-a1`) | 2 | 2.67 / 3.10 | 1.49 / 2.02 | 1.08 / 1.47 | 1.20 / 2.81 | 0.0% | 483 |
| WAP, erasure coding, every peer told at once (`B32`) | 2 | 1.49 / 1.78 | 0.94 / 1.24 | 0.43 / 0.98 | 0.72 / 1.57 | 0.3% | 625 |
| WAP, erasure coding, cap of 1 (`B32-a1`) | 2 | 1.39 / 1.62 | 1.04 / 1.41 | 0.59 / 1.13 | 0.74 / 1.48 | 0.0% | 162 |
| Plain chunks, 64 requests per peer (`A-w64`) | 1 | 0.95 / 1.48 | 0.47 / 0.85 | 0.23 / 0.60 | 0.35 / 1.11 | 0.0% | 44 |
| Erasure coding, 64 requests per peer (`B32-w64`) | 1 | 0.81 / 1.10 | 0.41 / 0.80 | 0.21 / 0.49 | 0.29 / 0.89 | 0.0% | 48 |

Change against `A` at 14 nodes:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops | Announcements a small node sends | Announcements a node sends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| The cap at the devnet's ratio, 1 peer per round (`A-a1`) | -7% | -7% | +3% | +21% | +20% | -7% | -72% | -51% | -71% |
| Erasure coding (`B32`) | -48% | -47% | -35% | -52% | -28% | -48% | -63% | -42% | -55% |
| Both (`B32-a1`) | -52% | -51% | -28% | -33% | -27% | -51% | -91% | -76% | -83% |

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| 64 requests per peer (`A-w64`) | -67% | -56% | -68% | -74% | -65% | -63% | -97% |
| Erasure coding, 64 requests per peer (`B32-w64`) | -72% | -67% | -72% | -76% | -71% | -70% | -97% |

The same changes at 20 nodes:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops | Announcements a small node sends | Announcements a node sends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| The cap at the devnet's ratio, 2 peers per round (`A-a2`) | -15% | -13% | -3% | +11% | +10% | -15% | -73% | -51% | -71% |
| Erasure coding (`B32`) | -49% | -46% | -27% | -33% | -19% | -48% | -51% | -43% | -51% |
| Both (`B32-a2`) | -55% | -53% | -26% | -35% | -25% | -54% | -86% | -75% | -83% |

### 9. What the shaper itself does

Two changes to the shaper, on `A` and `B32`, one run each, tell how much of the problem is the shaper's own
making. Not much.

**Without the jitter.** The shaper of the devnets delays each packet of a small or large node by a random time,
which reorders packets, and QUIC resends packets it takes for lost. Without it a small node needs 12% less time
with plain chunks (2.51 s against 2.85 s) and 10% less with coded ones. Its queue drops a third fewer packets with
plain chunks and a quarter fewer with coded ones.

**With a queue ten times as long.** The queue of a small node drops 84% fewer packets with plain chunks and none
with coded ones, and the node is no faster with plain chunks: 3.06 s against 2.85 s. Packets that were dropped now
wait: the backlog of the queue would take 0.7 s to drain at the 95th percentile of its samples and over a second
at worst, and more requests time out, 1,432 per slot against 1,296. The congestion is in what a small node has to
send in those two seconds, not in the length of the queue.

Erasure coding takes 48% and 56% off the time of a small node under the two changes. Its gain survives both. No
run was made without the shaper.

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

### 10. Not every node linked: 8 peers per node

In every run above each node is a peer of every other, so every node is a peer of the publisher. On a devnet two
nodes in five are. Here each node keeps 8 of its 19 peers, chosen so that any two nodes are two hops apart at
most: 8 of the 19 other nodes, 42%, are peers of a publisher. Rates, queues and proofs stay as with 19 peers, so
that only the links change. That changes more than who is next to the publisher: it pushes its 128 chunk copies
to 8 peers, 16 each, and a node has 8 peers to ask, not 19. One run each.

The levers keep their order and most of their size. 64 requests per peer take 64% off the time of a small node,
where it was 72% with every node linked. Erasure coding takes 42% off, where it was 49%, and erasure coding with
four requests per peer 59%, where it was 72%. So a large effect of the request limit does not need every node to
be a peer of the publisher: with 11 of the 19 other nodes two hops away it is nearly as large. How much of the
72% that adjacency adds, the runs do not separate.

Two things change. Plain chunks with 64 requests per peer are now ahead of erasure coding with four, 0.99 s
against 1.13 s for a small node, where the two were level. And the cap gives a small node 3%, not 15%, though its
queue still drops 60% fewer packets: a node with 8 peers has less to announce, the queue of a small node drops a
quarter of what it drops with 19 peers, and two of 8 peers per round is a milder cap than two of 19.

With fewer peers to pull from, plain chunks at one request per peer (`A`) are slower for the well connected: a
supernode needs 1.45 s, not 0.93 s.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Small nodes without one when the next slot starts | Packets a small node's uplink drops per slot | Aggregates per committee |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 1 | 2.75 / 3.32 | 1.72 / 2.41 | 1.45 / 2.14 | 1.58 / 2.92 | 0.0% | 606 | 1.76 |
| WAP, plain chunks, cap of 2 (`A-a2`) | 1 | 2.65 / 3.29 | 1.71 / 2.49 | 1.52 / 2.04 | 1.66 / 2.86 | 0.0% | 240 | 1.75 |
| WAP, erasure coding, every peer told at once (`B32`) | 1 | 1.60 / 2.03 | 1.11 / 1.45 | 0.92 / 1.34 | 1.02 / 1.77 | 0.0% | 304 | 1.60 |
| Plain chunks, 64 requests per peer (`A-w64`) | 1 | 0.99 / 1.65 | 0.55 / 1.08 | 0.52 / 1.11 | 0.56 / 1.27 | 0.0% | 91 | 1.33 |
| Erasure coding, 4 requests per peer (`B32-w4`) | 1 | 1.13 / 1.56 | 0.63 / 1.10 | 0.57 / 1.08 | 0.61 / 1.32 | 0.0% | 165 | 1.36 |

Change against `A` with 8 peers per node:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| The cap, 2 peers per round (`A-a2`) | -3% | -1% | -0% | +5% | +5% | -2% | -60% |
| Erasure coding (`B32`) | -42% | -39% | -36% | -36% | -35% | -39% | -50% |
| 64 requests per peer (`A-w64`) | -64% | -50% | -68% | -64% | -65% | -56% | -85% |
| Erasure coding and 4 requests per peer (`B32-w4`) | -59% | -53% | -63% | -61% | -61% | -55% | -73% |

The same changes with every node linked, 19 peers per node:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops |
|---|---:|---:|---:|---:|---:|---:|---:|
| The cap, 2 peers per round (`A-a2`) | -15% | -13% | -3% | +11% | +10% | -15% | -73% |
| Erasure coding (`B32`) | -49% | -46% | -27% | -33% | -19% | -48% | -51% |
| 64 requests per peer (`A-w64`) | -72% | -60% | -68% | -66% | -62% | -67% | -99% |
| Erasure coding and 4 requests per peer (`B32-w4`) | -72% | -67% | -66% | -69% | -63% | -71% | -96% |

### 11. The cap as written, with a higher request limit

The EIP now has the cap. These runs, made on 2026-12-13, keep it as written, six peers per round, and raise the
limit of requests per peer. One run each.

**With the cap in place the limit still weighs the most.** Two, four, eight and 64 requests per peer take 21%,
41%, 55% and 69% off the time of a small node, and 10%, 24%, 43% and 59% off that of a supernode. The uplink of a
small node drops 1,098, 747, 453 and 101 packets per slot, where it dropped 1,515 with the cap alone. Erasure
coding with four requests per peer, on top of the cap, takes a small node to 0.84 s, 69% less, and its drops to
199.

**The cap as written costs little at a higher limit.** Section 5 found that two peers per round cost a small node
16% and a supernode 78% at 64 requests per peer. Six peers per round cost a small node 3% and a supernode 22%
there, 0.83 s against 0.81 s and 0.39 s against 0.32 s. At two, four and eight requests per peer a small node is
5%, 8% and 0% faster with the cap than without, and its uplink drops a quarter to over a third fewer packets.
With erasure coding and four requests per peer the cap costs a small node 6%, 0.84 s against 0.79 s.

These are single runs: a difference of a few percent is within the spread given under "Method". What they do not
change: the engine serves whatever it is asked for, so what a higher limit costs a node that serves stays
unmeasured.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Packets a small node's uplink drops per slot | Request timeouts of a small node per slot | Aggregates per committee |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, cap of 6 (`A-a6`) | 3 | 2.69 / 3.04 | 1.11 / 1.51 | 0.95 / 1.24 | 1.03 / 2.79 | 1,515 | 1,142 | 1.67 |
| Plain chunks, cap of 6, 2 requests per peer (`A-a6-w2`) | 1 | 2.14 / 2.63 | 1.01 / 1.35 | 0.86 / 1.13 | 0.94 / 2.33 | 1,098 | 1,285 | 1.59 |
| Plain chunks, cap of 6, 4 requests per peer (`A-a6-w4`) | 1 | 1.59 / 2.16 | 0.91 / 1.23 | 0.73 / 1.05 | 0.84 / 1.75 | 747 | 891 | 1.46 |
| Plain chunks, cap of 6, 8 requests per peer (`A-a6-w8`) | 1 | 1.22 / 1.70 | 0.77 / 1.08 | 0.54 / 1.00 | 0.67 / 1.37 | 453 | 483 | 1.39 |
| Plain chunks, cap of 6, 64 requests per peer (`A-a6-w64`) | 1 | 0.83 / 1.24 | 0.47 / 0.94 | 0.39 / 0.83 | 0.46 / 1.00 | 101 | 272 | 1.20 |
| WAP, erasure coding, cap of 6 (`B32-a6`) | 3 | 1.34 / 1.60 | 0.88 / 1.14 | 0.54 / 1.05 | 0.78 / 1.42 | 761 | 234 | 1.36 |
| Erasure coding, cap of 6, 4 requests per peer (`B32-a6-w4`) | 1 | 0.84 / 1.17 | 0.52 / 0.94 | 0.37 / 0.84 | 0.43 / 0.97 | 199 | 80 | 1.14 |

Change against `A-a6`, the cap alone:

| | Small: median | Small: p95 | Large: median | Supernode: median | All nodes: median | All nodes: p95 | Packets a small node's uplink drops | Announcements a small node sends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 requests per peer (`A-a6-w2`) | -21% | -14% | -9% | -10% | -8% | -16% | -28% | -21% |
| 4 requests per peer (`A-a6-w4`) | -41% | -29% | -18% | -24% | -18% | -37% | -51% | -40% |
| 8 requests per peer (`A-a6-w8`) | -55% | -44% | -30% | -43% | -35% | -51% | -70% | -50% |
| 64 requests per peer (`A-a6-w64`) | -69% | -59% | -57% | -59% | -55% | -64% | -93% | -65% |
| Erasure coding (`B32-a6`) | -50% | -47% | -20% | -44% | -24% | -49% | -50% | -44% |
| Erasure coding and 4 requests per peer (`B32-a6-w4`) | -69% | -62% | -53% | -61% | -58% | -65% | -87% | -68% |

The same limits without the cap and with it:

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Packets a small node's uplink drops per slot | Aggregates per committee |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, 2 requests per peer (`A-w2`) | 1 | 2.25 / 2.80 | 1.02 / 1.41 | 0.84 / 1.14 | 0.93 / 2.44 | 1,747 | 1.59 |
| Plain chunks, cap of 6, 2 requests per peer (`A-a6-w2`) | 1 | 2.14 / 2.63 | 1.01 / 1.35 | 0.86 / 1.13 | 0.94 / 2.33 | 1,098 | 1.59 |
| Plain chunks, 4 requests per peer (`A-w4`) | 1 | 1.73 / 2.43 | 0.90 / 1.30 | 0.73 / 1.04 | 0.84 / 1.92 | 1,159 | 1.52 |
| Plain chunks, cap of 6, 4 requests per peer (`A-a6-w4`) | 1 | 1.59 / 2.16 | 0.91 / 1.23 | 0.73 / 1.05 | 0.84 / 1.75 | 747 | 1.46 |
| Plain chunks, 8 requests per peer (`A-w8`) | 1 | 1.22 / 1.76 | 0.73 / 1.03 | 0.51 / 0.96 | 0.68 / 1.40 | 612 | 1.37 |
| Plain chunks, cap of 6, 8 requests per peer (`A-a6-w8`) | 1 | 1.22 / 1.70 | 0.77 / 1.08 | 0.54 / 1.00 | 0.67 / 1.37 | 453 | 1.39 |
| Plain chunks, 64 requests per peer (`A-w64`) | 2 | 0.81 / 1.29 | 0.39 / 0.81 | 0.32 / 0.70 | 0.38 / 0.97 | 33 | 1.14 |
| Plain chunks, cap of 6, 64 requests per peer (`A-a6-w64`) | 1 | 0.83 / 1.24 | 0.47 / 0.94 | 0.39 / 0.83 | 0.46 / 1.00 | 101 | 1.20 |
| Erasure coding, 4 requests per peer (`B32-w4`) | 2 | 0.79 / 1.05 | 0.41 / 0.78 | 0.29 / 0.51 | 0.37 / 0.87 | 88 | 1.04 |
| Erasure coding, cap of 6, 4 requests per peer (`B32-a6-w4`) | 1 | 0.84 / 1.17 | 0.52 / 0.94 | 0.37 / 0.84 | 0.43 / 0.97 | 199 | 1.14 |

### 12. A simulator of the same rules

`woof-sim.js` in `github.com/satushh/seacast-toy` (shown at
`https://satushh.github.io/seacast-toy/woof-levers.html`) runs the rules of this engine one event at a time, on
the layouts of this testbed and on the shape of the devnets: 182 nodes, 70 peers each, proofs of 200,000 bytes. It
was not fitted to the times of this report. One choice was set from the packet counts of section 1: every
announcement and every request is a packet of its own. Its queues delay packets where the shaper drops them.

**Against this report** (`node woof-check.js 8` in that repository). The 76 medians of the layout with every node
linked are 10% from the measured ones on average and 29% at most, small nodes about a fifth too fast. The 20
medians with 8 peers per node are 6% off on average and 17% at most. Its medians for the five arms of section 11
were written down before those runs were analysed: they are 8% from the measured ones on average, 24% at most.

**At the shape of the devnets**, 6 slots pooled: the median time of a small node, the time until every node holds
an aggregate of every committee, and the most packets waiting on the uplink of a small node, of which the shaper
of the devnets holds 1,000.

| | Small node | Every node | Packets waiting, at most |
|---|---:|---:|---:|
| The EIP before the cap | 1.57 s | 2.36 s | 7,300 |
| The cap, six peers per round | 1.40 s (11% less) | 1.85 s | 1,200 |
| Erasure coding | 1.14 s (28% less) | 1.79 s | 4,000 |
| Eight requests per peer | 0.96 s (39% less) | 1.55 s | 2,200 |
| The cap and eight requests per peer | 0.96 s (39% less) | 1.51 s | 560 |
| The cap, erasure coding and four requests per peer | 0.94 s (40% less) | 1.55 s | 850 |
| 64 requests per peer | 0.71 s (55% less) | 1.06 s | 540 |

On time the three come in the order measured here, with smaller sizes. On what waits on an uplink the order of
the cap, the coding and eight requests per peer is the reverse: of these the cap brings it nearest to what the
shaper holds. A limit of 64 alone does as much. The simulator drops no packet, so it cannot say what the drops
above 1,000 cost: on this testbed, where they are heaviest, small nodes were about a fifth slower than it says.
What waits is counted in the messages of the engine, a stand-in for the queue of the shaper.

**Other engines.** Lighthouse (`sigp/lighthouse`, branch `pq-devnet-2-wap`, commit `9af3c00`) runs the same rules
with other choices: it asks at once where this engine waits for its 10 ms tick, asks the peer that left the
fewest requests unanswered, lets haves and requests overtake queued chunks, and stops pulling an aggregate once it
holds another of the committee. Neither engine applies the limit when it serves. With the choices of Lighthouse
in the simulator and the cap as the baseline (4 slots pooled), a small node needs 1.01 s where it needs 1.39 s
with the choices of this engine. Eight requests per peer then take 29% off (31% with this engine's choices) and
erasure coding 12% (15%), and without the cap a small node needs 29% more (12%). The order holds. The Lighthouse
branch also carries an experiment with 8 and 16 requests per peer for the aggregate a local aggregation duty
waits on (`common/pq_measurement/src/wap/acceleration.rs`). Lodestar (`ChainSafe/lodestar`, branch
`pq-devnet-2-wap`, commit `57d9bbb`) also asks as chunks arrive, has one request per peer fixed in its code, and
serves all but the first chunk of a larger request on its next 50 ms tick, so a higher limit would gain less from
the peers that run it. These are readings of the two branches, not runs of them.

## How far this carries

These are numbers of the model. What should carry to the devnets is what each change does and, as far as the runs
show it, why. The sizes should not be quoted for a devnet.

- **19 peers, all linked, not 70 among 182 nodes.** The scale answers that for the load of a link, not for the rest. A node
  can ask 19 peers at once, not 70, which slows the pull of a plain proof. The publisher pushes its 128 chunk
  copies to 19 peers, 6.7 each, where 70 peers get 1.8 each, and every node here is a peer of the publisher, which
  speeds it. Which of the two wins is not known, so neither is the direction in which the gain of erasure coding
  moves.
- **What does not shrink.** A proof is 64 chunks at any size, so requests, their acknowledgements and the Merkle
  branch of a chunk weigh more here. A coded proof arrives with 32 branches where a plain one needs 64: that saves
  11% of the bytes of a proof here and 3% at 200 kB. A plain chunk fits one packet here and takes three there, and
  the queue of the shaper counts packets. The request timeout grows with the chunk: 514 ms and 527 ms here for
  plain and coded chunks, 550 ms and 600 ms at full size.
- **The cap, in particular.** A small node sends 3,653 announcements per slot, and its uplink is offered 11,456
  packets. The first counts messages of the engine and the second packets of the kernel, sent or dropped, so their
  ratio does not say which share of the queue announcements take. With 70 peers a node has more peers to announce
  to. That does not make the measured gain a lower bound: a queue that overflows does not answer in proportion,
  and the model may sit closer to that edge than a devnet node, or further.
- **The request limit, in particular.** Where every node is a peer of the publisher, a node with 64 requests per
  peer can take a whole proof from the publisher in one round trip. Section 10 unlinks most of them, and a large
  effect stays: 64% against 72%. The first experiment, ten nodes with four peers each and up to three hops, found
  the same: 2.93 s to 0.69 s. With 70 peers more than the size is open: a node can then ask 70 peers for a chunk
  each, which may leave a higher limit less to gain, and whether the limit is still the largest of the three
  levers there is not shown. And one cost is understated here, the one the limit is there for: on a devnet a
  publisher has 70 peers to serve with proofs of full size, 14 MB at once, which takes a supernode 0.1 s and a
  small node 7 s. Here it is 1 MB, 2 s for a small node (section 5), and the engine never refuses a request.
- **Validators.** Committees of one or two: an aggregate carries one or two signatures, and suppression has one
  later aggregator to act on, not three.
- **Padded proofs.** The model leaves out what leanVM costs: proving, merging and verifying a proof. On a devnet
  they share the CPU with the network.
- **One client, one machine.** Prysm only. The execution clients and what else shares an uplink on a devnet host
  are not shaped here. The round trips between regions are public figures.
- **Statistics.** Three runs of 32 slots for the two by two and gossipsub, one or two for the rest. The runs of an
  arm are 1% to 6% apart for small nodes, gossipsub aside (1.48, 1.07 and 1.08 s), and up to 10% for supernodes
  (`B32`: 0.59 s to 0.65 s). A difference of a few percent between two arms is within that. The pairs of a slot
  share its burst: they are not independent samples.

## What to do

1. **Take the cap on the announce and pull branch, knowing its price.** It is small and does what it claims: the
   uplinks of small nodes drop far fewer packets. In this model it costs supernodes, and the median over all
   nodes, 3% to 11%. For the push branch the model gives no reason: no time gained for a small node, a quarter
   lost for a supernode.
2. **Reopen `MAX_REQUESTS_PER_PEER`.** Until the commit that adds the cap, the EIP listed the dissemination
   parameters among its open questions as "not tuned for proofs", and named this limit. The commit removes that
   bullet and keeps the limit at one. In both experiments it is the lever with the largest effect, and it holds
   where most nodes are two hops from the publisher. Eight requests per peer already took 57% off the time of a
   small node and three quarters off what its uplink drops. The runs do not say which value is right. What a
   reopened question has to cover: what the serving side accepts, clients with different values, how requests
   spread over peers, and what a publisher with a slow uplink can bear. A small value is the safe direction: a
   large one lets every peer ask the publisher for the whole proof.
3. **Test erasure coding on a devnet.** It changes the root an aggregator signs, so every client needs it. Measured
   here with it: one, four and 64 requests per peer, and two spare requests at one request per peer. Still to
   measure: two requests per peer, one spare request, and spare requests with a higher limit.
4. **Judge the cap and the limit together.** With plain chunks, 64 requests per peer and two peers per round, the
   cap cost more than it gave. As written, with six per round, it cost a small node 3% at 64 requests per peer and
   nothing at eight or fewer (section 11).
5. **Ask for one sentence in the EIP**: whether a `have` sent with a request counts against `ANNOUNCE_PEERS`.
6. **Measure on a devnet** what "To confirm on a devnet" lists, before quoting any size from this report.

## Is this enough for a pull request against the EIP?

Not yet, for either change. The question was put to a third independent review (below), with the EIP at the head
of its pull request (ethereum/EIPs#12792, a draft, commit `2d8a596`) and every comment made on it.

- **The request limit.** The author gave his reason for a limit of one on the pull request: a node that announced
  to 100 peers can be asked for one chunk by each, and no more. The runs here show what a higher limit gives the
  node that asks. They do not show what it costs the node that serves. The engine serves whatever it is asked for
  (`beacon-chain/p2p/woof/dissemination.go:88`), a node has 19 peers at most, a proof is 54 kB where a devnet
  has 200 kB or more, and small nodes published five of the 1,024 first aggregates of the `A-w64` runs and one in
  the `B32-w4` runs. With the cap as written the limit weighs as much (section 11), on the same engine and network. That supports asking for the question to be
  reopened. It does not give a value to put in place of one.
- **Erasure coding.** The EIP already names it as a possible extension. This branch has an answer to most of what
  a design for several clients must fix: the layout of the data chunks
  (`beacon-chain/core/pq/proof_chunks_coding.go:106`), the check of a rebuilt proof against the signed root
  (`beacon-chain/core/pq/proof_chunks_coding.go:136`), and what a node serves once it rebuilt a proof
  (`beacon-chain/p2p/woof/woof.go:381`). Two things it lacks. The code is the default matrix of one library
  (`beacon-chain/core/pq/proof_chunks_coding.go:89`), which binds no other client, and no test vector pins it.
  And a network has no way to switch to it: every node sets a flag. That is a proposal of its own, larger than a
  patch to someone else's draft.
- **What fits the evidence now** is a comment to the authors that links the post, takes up the serving concern,
  and asks which comparison with a serving side that applies the limit they would want to see.

What would change this, in order. First, a serving side that applies the limit, and a record of what each node
serves and when: the cap as written with limits of two, four, eight and 64 is now section 11. Second, small nodes as publishers, with
proofs of full size. Third, the comparison with 8 peers per node at equal publication counts, with more than one
run. No run on one machine gives 70 peers to serve, several clients, or leanVM sharing the CPU.

## Independent reviews

Codex (gpt-6-astra) reviewed this work three times on 2026-12-12, read-only, in a copy of the branch. Prompts,
answers and materials are in `../ec-experiment-out/review-2026-12-12/`.

**The method and the first results.** It recomputed the medians of the small nodes for `A`, `A-a2` and `B32` from
the raw telemetry of two runs with its own parser and found the same values, and the same 73% for the drops. It
found the three stages of the shaper valid, the queue of 1,000 packets right for the tiers of the devnets, and the
rotation of the cap faithful to the commit of the EIP. It found two faults of the analysis, both fixed: runs that
had not finished were taken in, and the gossipsub traffic was not read because of an image tag. Neither touched a
time or a drop count. The second is what makes the bytes of gossipsub available. It challenged three readings:
the size of the erasure coding gain does not carry to 70 peers, the gain of the cap is not shown to be a lower
bound, and part of the erasure coding gain could be the lower number of aggregates. The first two are in "How far
this carries", the third became section 4. It also showed that "one round trip at a time" was not the right
account of the tail of section 3: the last chunks are held by nearly every node while a node waits for them.

**The report.** It parsed the telemetry of 54 runs again and found the tables right, with the medians of `A-w64`,
`B32-w4` and `B32-s2` and the drops of `A` and `A-w64` recomputed from raw counters. It found ten places where the
prose said more, or something else, than the data: among them a spread between runs given as 1% to 2% where one
arm has 6%, "143 copies" where the counter says 136, "nothing late" where one committee had no aggregate, and a
table of means of medians under a heading of medians. All are corrected. It asked for the causal claims to be
worded as readings: that the limit makes the storm of small packets, and that three points of the erasure coding
gain come from suppression. It asked for what the request limit flag does in this engine to stand next to its
result, with the full connectivity of the model, and for the recommendations to keep to the combinations that
were run. Sections 4, 5 and 8, the answer and "What to do" were rewritten for it.

Both reviews named the full linking of the model as its largest unknown. Section 10 was run after them.

**Whether this supports a pull request.** With the EIP and the comments on its pull request before it, it parsed
30 runs again with its own code: the five with 8 peers per node and the 25 behind the post. Every number of
section 10 and of the post agrees, with the 16 bars and the 36 medians and 95th percentiles of the two figures,
and the layout with 8 peers has the two hops it claims. It found seven sentences that said more than the runs do,
all corrected: the baseline was called WOOF as the EIP has it today, though the EIP now has the cap; the spread
between runs was given without saying that it is the one of small nodes; "42% of the nodes" lacked its
denominator; the runs with 8 peers were said to show that full linking is not what makes the effect of the
request limit, where they show that a large effect does not need it; the commit was said to close the question of
the limit; a share of announcements in the packets of an uplink was still given; and "within 0.2 s of gossipsub"
did not say that it is at the median. Its answer to the question is the section above. It named what limits the
result most: nothing here combines 70 peers, proofs of full size and a serving side that applies the limit.

**The simulator.** On 2026-12-13 Codex reviewed `woof-sim.js` of section 12 against this engine, read-only in a
copy of the branch (`../ec-experiment-out/review-2026-12-13/`). It reproduced the check against this report: every
median, chunk time and publication ratio the simulator is compared with matches the tables here, the gaps are
those given in section 12, and so are the numbers at the shape of the devnets. Its verdict: sound as qualified
evidence beside the testbed, not as evidence of sizes on a devnet, since queues that never drop cannot establish
them. It found no fault in the chunk sets, the request budget of the coding, the timeouts, the rule of serving or
the wake-ups of the engine. It listed where the simulator simplifies: a full send queue refuses a message, the
haves and requests of a tick to a peer leave together, a proof is rebuilt and checked in no time, and an
aggregator stays silent once its node holds any aggregate of its committee. The order in which the cap takes the
peers followed the nodes and not their IDs: it was corrected, and the capped rows moved by 0.02 s at most. Two
sentences it rejected were removed: that the cap is the only change that keeps the uplink near what the shaper
holds (64 requests per peer alone does too), and that the cap gains more on a devnet than the simulator shows.

Three things it asked for cannot be done here: a trace of a small node of a devnet to calibrate the model against,
the same comparison with 70 peers and proofs at full size, and a record of which request brought which chunk.

## To confirm on a devnet

- On a small node, the packets its Brakebear queue drops per slot, by second of the slot. Brakebear exports them.
  The model, at 0.27 of the size, says 2,400 per slot, nearly all in the two seconds after 7.2 s.
- The time to hold a verified aggregate per node class, from the `pq.aggregate_received` and
  `pq.aggregate_processed` events. The model says three times longer on a small node than on a supernode.
- Peers per node by client, and the size of a proof by committee size: the two numbers the scale rests on.
- Which clients share the uplink of a host, and what else crosses it.
- Per request: the peer, the chunk, when it was sent and when it was served or given up. The telemetry of today
  records when a chunk arrived, which cannot tell a slow peer from a late announcement.
- The same arms side by side on one devnet: a calibration alone does not choose a parameter.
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
| `data/devnet-14/`, `data/devnet-8peers/`, `data/devnet-nojitter/`, `data/devnet-longqueue/` | The same for the other scale, for 8 peers per node and for the two changes to the shaper |
| `../ec-experiment-out/` | Raw output of every run: telemetry, counters, queue samples, logs. Not committed |
