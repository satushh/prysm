# Erasure coded proof chunks for WOOF aggregates: does it help?

Experiment of 2026-12-11 on the local branch `pq-devnet-2-wap-ec`, based on `origin/pq-devnet-2-wap` (624aa1ee9e).
Harness and commands: [README.md](README.md). Raw CSVs: [data/](data/).

## Answer

**Yes. On the announce-and-pull transport (WAP), erasure coding with 32 data chunks out of 64 cut the time to get
an aggregate proof by 38 to 76% in every scenario, at no measurable cost in bytes or CPU.** It did not make WAP
as fast as gossipsub on a clean network.

| Median / 95th percentile, seconds | WAP, no EC | WAP + EC (k=32) | Change | Gossipsub |
|---|---:|---:|---:|---:|
| **A node holds a verified aggregate of the slot** (the figure) | | | | |
| (i) latency, jitter and bandwidth | 2.9 / 4.2 | 0.7 / 2.5 | -76% / -40% | 0.6 / 0.9 |
| (ii) + 1% loss | 3.7 / 5.1 | 1.7 / 2.9 | -54% / -42% | 1.5 / 2.4 |
| (iii) + 20% withholders | 5.0 / 7.3 | 1.7 / 4.1 | -65% / -44% | not applicable |
| **Whole proof of one aggregate at one node** | | | | |
| (i) latency, jitter and bandwidth | 3.3 / 4.7 | 1.9 / 2.6 | -42% / -44% | 0.5 / 0.9 |
| (ii) + 1% loss | 4.1 / 5.7 | 2.3 / 3.6 | -43% / -38% | 1.5 / 2.8 |
| (iii) + 20% withholders | 5.5 / 8.3 | 2.7 / 5.1 | -52% / -38% | not applicable |

What else changed with EC on WAP:

- **Fewer duplicate aggregates.** Without loss, 2.2 aggregates were published per slot instead of 3.5 (four
  aggregators per committee, 600 ms apart). 47% of the nodes held a verified aggregate before the second
  aggregator's turn, against 0% without EC, so later aggregators could stay silent more often.
- **Bytes: the same per aggregate, fewer per slot.** An aggregate cost 1.60 MB summed over the ten nodes with EC and
  1.70 MB without (1.73 and 1.71 MB with 1% loss). A node stops at 32 chunks, each twice the size. Because fewer
  aggregates were published, a node sent 41% fewer bytes per slot on the topic without loss.
- **Fewer request timeouts**: 12 per aggregate instead of 27 with 1% loss, 33 instead of 98 with withholders.
- **CPU**: about 1.0 ms of Reed-Solomon encoding and 0.5 ms of decoding per node and slot.

Against the other transports:

- **Gossipsub was the fastest on a clean network**, and every node still got a verified aggregate in every slot.
  With 1% loss WAP + EC came close to it (1.7 s against 1.5 s at the median).
- **WOOF with pushes and no EC** (what `pq-devnet-2-waggle` ran) matched gossipsub without loss (0.7 / 1.0 s) but
  fell back to pulling under loss (3.1 / 4.1 s), where WAP + EC was almost twice as fast.

Two things limit how far the gain generalises, both detailed under [Limitations](#limitations):

1. Part of the gain at the first hop is specific to this topology. With four peers per node and each chunk pushed
   to two of them, the peers of the aggregator receive exactly 32 chunks by push, which is all EC needs. They
   had the proof in 0.4 s against 2.4 s without EC. Two hops away the gain was 44% (2.2 s against 4.0 s).
2. Needing 32 chunks instead of 64 halves the number of pull rounds whatever the loss. The experiment does not
   separate that from the freedom to rebuild from any 32 chunks.

## The figure

![Time for a node to hold a verified aggregate of the slot, with and without erasure coding, and on gossipsub](data/ec-vs-no-ec-vs-gossipsub.png)

Each curve is the share of (slot, node) pairs where the node holds a verified aggregate proof of the slot's
committee, against the time since the first aggregator of the slot published. Nodes that published an aggregate
of the slot themselves are left out. This measure is the same on every transport: gossipsub drops an aggregate
that another one already covers, so it cannot be compared per aggregate.

## What was compared

| Arm | Transport | Source | Flags |
|---|---|---|---|
| A | WOOF over Waggle, announce and pull (`PUSH_PHASE` 0, `REQUEST_DELAY` 0), 64 plain chunks | `pq-devnet-2-wap-ec` at 9e02ed825a | none |
| B32 | The same, with erasure coding: any 32 of the 64 chunks rebuild the proof | the same image as A | `--woof-ec --woof-ec-data-chunks=32` on the beacon node and the validator client |
| C | WOOF with pushes (`PUSH_PHASE` 250 ms, `REQUEST_DELAY` 100 ms), 64 plain chunks | `pq-devnet-2-waggle-ec` at 1551f7e24b: `origin/pq-devnet-2-waggle` with the same commit on top, EC off | none |
| D | Gossipsub, the whole proof in one message | `origin/pq-devnet-2` at 57b95556fb, unchanged | none |

Arms A and C run the same code and differ only in the two profile constants of `beacon-chain/p2p/woof/woof.go:120`.
Three runs per arm, 30 slots per scenario and run, on 2026-12-11 between 00:27 and 05:23 UTC, the arms interleaved.

## Network and method

**Nodes.** Ten Prysm beacon nodes, each with geth and a validator client of 64 validators (640 in all), launched
with `ethereum-package@pq` on Kurtosis. PQ fork at genesis, mainnet preset, 12 s slots. One committee of 20
validators per slot, with four aggregators that publish 600 ms apart from 7.2 s into the slot, and skip their
turn when their node already holds an aggregate covering theirs. These are the timings of pq-devnet-2.

**Proofs are real.** Every arm proves and verifies with leanVM. Proofs were 150 to 172 kB (median 163 kB),
proving took about 60 to 90 ms and verifying 9 ms. Real proving was not a bottleneck on this machine, so no fake-proof
flag was added.

**Topology.** `--p2p-max-peers` does not cap anything at this size, so the links are cut at the network layer:
node i is linked to nodes i +- 1 and i +- 3 (mod 10). Every node has four peers and the diameter is three hops.
The same graph is applied by node index in every arm and run.

**Emulation**, with `tc` on the beacon-to-beacon traffic of every node, by node index:

| | Value |
|---|---|
| One-way delay | 50 to 150 ms per node (60, 70, 80, 87, 97, 107, 117, 124, 134, 144 ms), 10% jitter, no reordering. Round trips are 130 to 280 ms. |
| Bandwidth | 50 Mbit/s up and 100 Mbit/s down on eight nodes, 1 Gbit/s on nodes 1 and 6 |
| Loss, scenarios (ii) and (iii) | 1% of the packets a node sends to other beacon nodes |
| Withholders, scenario (iii) | Nodes 4 and 9 announce and request chunks as usual but never send a chunk of an aggregate of another node. Every other node has exactly one of them among its four peers. |

Traffic between a beacon node and its execution or validator client is not shaped. Delay, unlinked pairs and
rate caps were checked with ping and iperf3.

**Scenarios** are cumulative and run back to back in one network: (i) slots 8 to 37, (ii) slots 40 to 69,
(iii) slots 72 to 101. Gossipsub has no counterpart of a node that announces but does not serve, so arm D has
no scenario (iii).

**Measures.** Every node runs on one host, so there is one clock.

- Time zero of an aggregate is the instant its beacon node hands it to the transport, which is when the WOOF
  engine pushes its first chunk, or gossipsub its message.
- Header received, whole proof rebuilt, proof verified: from the `pq` telemetry events of every node
  (`--telemetry-events=pq`), which all three branches already emit. No event was dropped in any run.
- Bytes on the aggregate topic, chunks received, request timeouts and Reed-Solomon CPU: from the `woof_*` and
  `pq_proof_chunk_coding_duration_seconds` counters this branch adds, read at the edges of each scenario window.
- Bytes on the wire: the `tc` counters of the shaped class of every node. They count every beacon-to-beacon byte,
  blocks and attestations included, and are the only byte measure gossipsub shares.

## Results

<!-- SUMMARY:BEGIN (generated by scripts/analyze.py, see data/summary.md) -->

### Scenario (i) latency, jitter and bandwidth

Per aggregate and node: latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over
(aggregate, receiving node) pairs. Header and whole proof: the pairs where it arrived. Verified: the pairs
whose node verified the proof, which a node skips for an aggregate another one already covers. On gossipsub the
header and the proof arrive together, and a node does not forward an aggregate it holds a covering one for,
so some pairs never get it.

| Arm | Runs | Aggregates | Pairs | Header | Whole proof | Whole proof, p50 of each run | Never got the proof | Verified pairs | Verified | Chunks held when rebuilt, mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 3 | 314 | 2826 | 371 / 709 / 748 | 3,321 / 4,707 / 4,841 | 3,312 / 3,311 / 3,325 | 0 (0.0%) | 668 | 2,523 / 4,259 / 4,758 | 64.0 |
| B32: WAP + EC, k=32 | 3 | 198 | 1782 | 383 / 711 / 754 | 1,913 / 2,635 / 2,854 | 1,908 / 1,941 / 1,902 | 0 (0.0%) | 815 | 519 / 2,549 / 2,704 | 32.0 |
| C: WOOF with pushes, no EC | 3 | 164 | 1476 | 156 / 263 / 310 | 713 / 1,019 / 1,196 | 713 / 709 / 722 | 0 (0.0%) | 907 | 713 / 999 / 1,143 | 64.0 |
| D: gossipsub, whole proof | 3 | 151 | 1359 | 545 / 938 / 1,121 | 545 / 938 / 1,121 | 532 / 530 / 571 | 124 (9.1%) | 960 | 536 / 899 / 1,078 | n/a |

The same latency to the whole proof, by the number of hops between the aggregator and the node, as p50 / p95 in ms:

| Arm | 1 hop | 2 hops | 3 hops |
|---|---:|---:|---:|
| A: WAP, no EC | 2,433 / 2,829 | 3,991 / 4,728 | 4,166 / 4,839 |
| B32: WAP + EC, k=32 | 423 / 628 | 2,246 / 2,655 | 2,429 / 2,839 |
| C: WOOF with pushes, no EC | 585 / 866 | 750 / 1,034 | 892 / 1,133 |
| D: gossipsub, whole proof | 381 / 583 | 672 / 884 | 893 / 1,240 |

Per slot (one committee, four aggregators staggered by 600 ms): aggregates published, and the time until a node
that did not publish holds a verified aggregate of the slot, in ms after the first publication of the slot.
This is what the figure plots.

| Arm | Slots | Published per slot, mean | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | Node holds a verified aggregate, p50 / p95 / p99 | p50 of each run | Never | Every node holds one, p50 / p95 | Block applied, s into the slot, p50 / p90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 90 | 3.49 | 0 / 0 / 4 / 38 / 48 | 0.51 | 0.00 | 2,927 / 4,192 / 4,689 | 2,943 / 2,927 / 2,900 | 0 of 586 | 4,014 / 4,713 | 0.73 / 1.09 |
| B32: WAP + EC, k=32 | 90 | 2.20 | 0 / 8 / 58 / 22 / 2 | 1.80 | 0.00 | 712 / 2,511 / 2,640 | 622 / 806 / 706 | 0 of 702 | 2,394 / 2,656 | 0.71 / 1.10 |
| C: WOOF with pushes, no EC | 90 | 1.82 | 0 / 24 / 58 / 8 / 0 | 2.18 | 0.00 | 710 / 1,001 / 1,140 | 730 / 705 / 702 | 0 of 736 | 916 / 1,136 | 0.72 / 1.09 |
| D: gossipsub, whole proof | 90 | 1.68 | 0 / 36 / 47 / 7 / 0 | 2.32 | 0.00 | 563 / 941 / 1,091 | 541 / 549 / 596 | 0 of 749 | 895 / 1,093 | 0.68 / 1.03 |

Bytes per node and per slot: WOOF messages on the aggregate topic as encoded (chunks, announcements, requests),
and every beacon-to-beacon byte on the wire, all protocols and topics, which is the measure gossipsub shares:

| Arm | Sent: chunks | Sent: announcements | Sent: requests | Received: chunks | Sent total, mean (max node) | Wire sent, mean (max node) | Wire received, mean | Request timeouts per slot | RS encode / decode CPU per slot, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 569,095 | 14,821 | 10,629 | 569,095 | 594,545 (726,586) | 1,400,917 (1,598,412) | 1,401,958 | 0.009 | n/a / n/a |
| B32: WAP + EC, k=32 | 346,635 | 3,029 | 2,404 | 346,635 | 352,068 (423,290) | 1,084,530 (1,230,107) | 1,085,421 | 0.066 | 1.031 / 0.498 |
| C: WOOF with pushes, no EC | 560,965 | 2,861 | 914 | 560,965 | 564,741 (619,520) | 1,335,583 (1,524,875) | 1,335,681 | 0.000 | n/a / n/a |
| D: gossipsub, whole proof | n/a | n/a | n/a | n/a | n/a (n/a) | 1,194,112 (1,359,957) | 1,195,525 | n/a | n/a / n/a |

Per published aggregate, summed over the ten nodes: bytes on the aggregate topic, chunks a node received
(new before it rebuilt the proof / new after / already held), and request timeouts:

| Arm | Aggregates | kB per aggregate | of which chunks / announcements / requests, kB | Chunks received per node: kept / surplus / duplicate | Request timeouts per aggregate |
|---|---:|---:|---:|---:|---:|
| A: WAP, no EC | 314 | 1,704 | 1,631 / 42.5 / 30.5 | 57.6 / 0.0 / 0.0 | 0.0 |
| B32: WAP + EC, k=32 | 198 | 1,600 | 1,576 / 13.8 / 10.9 | 28.8 / 0.0 / 0.1 | 0.3 |
| C: WOOF with pushes, no EC | 164 | 3,099 | 3,078 / 15.7 / 5.0 | 57.6 / 0.0 / 52.2 | 0.0 |

### Scenario (ii) + 1% loss

Per aggregate and node: latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over
(aggregate, receiving node) pairs. Header and whole proof: the pairs where it arrived. Verified: the pairs
whose node verified the proof, which a node skips for an aggregate another one already covers. On gossipsub the
header and the proof arrive together, and a node does not forward an aggregate it holds a covering one for,
so some pairs never get it.

| Arm | Runs | Aggregates | Pairs | Header | Whole proof | Whole proof, p50 of each run | Never got the proof | Verified pairs | Verified | Chunks held when rebuilt, mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 3 | 223 | 2034 | 381 / 739 / 838 | 4,089 / 5,721 / 6,276 | 4,035 / 4,136 / 4,075 | 0 (0.0%) | 939 | 3,553 / 5,281 / 5,896 | 64.0 |
| B32: WAP + EC, k=32 | 3 | 228 | 2079 | 393 / 769 / 1,023 | 2,338 / 3,561 / 3,988 | 2,268 / 2,370 / 2,352 | 0 (0.0%) | 865 | 1,481 / 3,360 / 3,986 | 32.0 |
| C: WOOF with pushes, no EC | 3 | 237 | 2151 | 175 / 314 / 398 | 3,143 / 4,431 / 4,867 | 3,208 / 3,121 / 3,102 | 0 (0.0%) | 936 | 2,978 / 4,136 / 4,592 | 64.0 |
| D: gossipsub, whole proof | 3 | 244 | 2205 | 1,503 / 2,825 / 3,469 | 1,503 / 2,825 / 3,469 | 1,528 / 1,502 / 1,497 | 390 (17.7%) | 833 | 1,322 / 2,429 / 2,823 | n/a |

The same latency to the whole proof, by the number of hops between the aggregator and the node, as p50 / p95 in ms:

| Arm | 1 hop | 2 hops | 3 hops |
|---|---:|---:|---:|
| A: WAP, no EC | 3,172 / 3,950 | 4,754 / 5,885 | 4,980 / 6,063 |
| B32: WAP + EC, k=32 | 1,257 / 1,870 | 2,781 / 3,684 | 3,031 / 3,883 |
| C: WOOF with pushes, no EC | 2,695 / 3,435 | 3,534 / 4,595 | 3,799 / 4,723 |
| D: gossipsub, whole proof | 1,119 / 1,853 | 2,026 / 2,875 | 2,730 / 3,817 |

Per slot (one committee, four aggregators staggered by 600 ms): aggregates published, and the time until a node
that did not publish holds a verified aggregate of the slot, in ms after the first publication of the slot.
This is what the figure plots.

| Arm | Slots | Published per slot, mean | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | Node holds a verified aggregate, p50 / p95 / p99 | p50 of each run | Never | Every node holds one, p50 / p95 | Block applied, s into the slot, p50 / p90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 90 | 2.51 | 0 / 10 / 37 / 30 / 13 | 0.54 | 0.94 | 3,706 / 5,071 / 5,692 | 3,739 / 3,704 / 3,669 | 0 of 677 | 4,924 / 5,813 | 2.44 / 3.85 |
| B32: WAP + EC, k=32 | 90 | 2.57 | 0 / 13 / 25 / 40 / 12 | 0.91 | 0.52 | 1,710 / 2,935 / 3,215 | 1,700 / 1,661 / 1,883 | 0 of 672 | 2,818 / 3,244 | 1.95 / 3.22 |
| C: WOOF with pushes, no EC | 90 | 2.66 | 0 / 5 / 37 / 32 / 16 | 0.57 | 0.78 | 3,074 / 4,141 / 4,554 | 3,201 / 3,041 / 3,019 | 0 of 663 | 3,880 / 4,688 | 2.33 / 3.73 |
| D: gossipsub, whole proof | 90 | 2.72 | 0 / 3 / 37 / 32 / 18 | 1.19 | 0.09 | 1,522 / 2,397 / 2,763 | 1,538 / 1,542 / 1,508 | 0 of 656 | 2,224 / 2,797 | 1.64 / 2.62 |

Bytes per node and per slot: WOOF messages on the aggregate topic as encoded (chunks, announcements, requests),
and every beacon-to-beacon byte on the wire, all protocols and topics, which is the measure gossipsub shares:

| Arm | Sent: chunks | Sent: announcements | Sent: requests | Received: chunks | Sent total, mean (max node) | Wire sent, mean (max node) | Wire received, mean | Request timeouts per slot | RS encode / decode CPU per slot, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 407,877 | 12,687 | 7,844 | 407,877 | 428,408 (548,174) | 1,193,765 (1,338,999) | 1,194,068 | 6.772 | n/a / n/a |
| B32: WAP + EC, k=32 | 433,868 | 6,216 | 3,268 | 433,868 | 443,353 (543,148) | 1,173,526 (1,348,514) | 1,172,184 | 3.104 | 1.208 / 0.543 |
| C: WOOF with pushes, no EC | 539,726 | 12,230 | 5,777 | 539,726 | 557,733 (680,573) | 1,333,035 (1,487,039) | 1,332,960 | 5.682 | n/a / n/a |
| D: gossipsub, whole proof | n/a | n/a | n/a | n/a | n/a (n/a) | 1,249,268 (1,358,510) | 1,249,867 | n/a | n/a / n/a |

Per published aggregate, summed over the ten nodes: bytes on the aggregate topic, chunks a node received
(new before it rebuilt the proof / new after / already held), and request timeouts:

| Arm | Aggregates | kB per aggregate | of which chunks / announcements / requests, kB | Chunks received per node: kept / surplus / duplicate | Request timeouts per aggregate |
|---|---:|---:|---:|---:|---:|
| A: WAP, no EC | 226 | 1,706 | 1,624 / 50.5 / 31.2 | 57.6 / 0.0 / 0.4 | 27.0 |
| B32: WAP + EC, k=32 | 231 | 1,727 | 1,690 / 24.2 / 12.7 | 28.8 / 0.3 / 2.2 | 12.1 |
| C: WOOF with pushes, no EC | 239 | 2,100 | 2,032 / 46.1 / 21.8 | 57.6 / 0.0 / 14.4 | 21.4 |

### Scenario (iii) + 20% withholders

Per aggregate and node: latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over
(aggregate, receiving node) pairs. Header and whole proof: the pairs where it arrived. Verified: the pairs
whose node verified the proof, which a node skips for an aggregate another one already covers. On gossipsub the
header and the proof arrive together, and a node does not forward an aggregate it holds a covering one for,
so some pairs never get it.

| Arm | Runs | Aggregates | Pairs | Header | Whole proof | Whole proof, p50 of each run | Never got the proof | Verified pairs | Verified | Chunks held when rebuilt, mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 3 | 238 | 2187 | 385 / 795 / 975 | 5,521 / 8,257 / 9,032 | 5,492 / 5,509 / 5,549 | 0 (0.0%) | 988 | 5,064 / 7,672 / 8,461 | 64.0 |
| B32: WAP + EC, k=32 | 3 | 221 | 2016 | 391 / 881 / 1,478 | 2,676 / 5,081 / 5,962 | 2,641 / 2,732 / 2,668 | 0 (0.0%) | 865 | 1,531 / 4,485 / 5,523 | 32.0 |
| C: WOOF with pushes, no EC | 3 | 226 | 2097 | 172 / 379 / 579 | 4,372 / 6,485 / 7,365 | 4,394 / 4,321 / 4,405 | 0 (0.0%) | 940 | 3,918 / 5,944 / 6,792 | 64.0 |

The same latency to the whole proof, by the number of hops between the aggregator and the node, as p50 / p95 in ms:

| Arm | 1 hop | 2 hops | 3 hops |
|---|---:|---:|---:|
| A: WAP, no EC | 4,672 / 6,003 | 6,680 / 8,434 | 7,066 / 8,833 |
| B32: WAP + EC, k=32 | 1,324 / 1,957 | 3,848 / 5,216 | 4,271 / 5,944 |
| C: WOOF with pushes, no EC | 3,514 / 5,186 | 4,993 / 6,761 | 5,573 / 7,211 |

Per slot (one committee, four aggregators staggered by 600 ms): aggregates published, and the time until a node
that did not publish holds a verified aggregate of the slot, in ms after the first publication of the slot.
This is what the figure plots.

| Arm | Slots | Published per slot, mean | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | Node holds a verified aggregate, p50 / p95 / p99 | p50 of each run | Never | Every node holds one, p50 / p95 | Block applied, s into the slot, p50 / p90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 90 | 2.70 | 0 / 7 / 24 / 48 / 11 | 0.36 | 0.94 | 4,997 / 7,290 / 7,889 | 5,116 / 4,888 / 4,892 | 0 of 662 | 7,085 / 8,040 | 2.59 / 4.01 |
| B32: WAP + EC, k=32 | 90 | 2.49 | 1 / 9 / 36 / 33 / 11 | 0.81 | 0.70 | 1,732 / 4,090 / 4,736 | 1,721 / 1,767 / 1,734 | 0 of 669 | 3,886 / 4,756 | 2.15 / 3.34 |
| C: WOOF with pushes, no EC | 90 | 2.59 | 0 / 12 / 29 / 33 / 16 | 0.28 | 1.13 | 3,981 / 5,726 / 6,444 | 4,065 / 4,010 / 3,938 | 0 of 674 | 5,502 / 6,488 | 2.49 / 3.83 |

Bytes per node and per slot: WOOF messages on the aggregate topic as encoded (chunks, announcements, requests),
and every beacon-to-beacon byte on the wire, all protocols and topics, which is the measure gossipsub shares:

| Arm | Sent: chunks | Sent: announcements | Sent: requests | Received: chunks | Sent total, mean (max node) | Wire sent, mean (max node) | Wire received, mean | Request timeouts per slot | RS encode / decode CPU per slot, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 436,241 | 15,161 | 9,668 | 436,241 | 461,070 (679,257) | 1,258,383 (1,564,150) | 1,258,484 | 26.383 | n/a / n/a |
| B32: WAP + EC, k=32 | 407,721 | 6,147 | 3,449 | 407,721 | 417,317 (573,288) | 1,152,265 (1,402,852) | 1,152,563 | 8.294 | 1.187 / 0.569 |
| C: WOOF with pushes, no EC | 472,412 | 13,003 | 7,007 | 472,412 | 492,422 (720,058) | 1,265,433 (1,565,231) | 1,264,723 | 19.787 | n/a / n/a |

Per published aggregate, summed over the ten nodes: bytes on the aggregate topic, chunks a node received
(new before it rebuilt the proof / new after / already held), and request timeouts:

| Arm | Aggregates | kB per aggregate | of which chunks / announcements / requests, kB | Chunks received per node: kept / surplus / duplicate | Request timeouts per aggregate |
|---|---:|---:|---:|---:|---:|
| A: WAP, no EC | 243 | 1,708 | 1,616 / 56.2 / 35.8 | 57.6 / 0.0 / 0.5 | 97.7 |
| B32: WAP + EC, k=32 | 224 | 1,677 | 1,638 / 24.7 / 13.9 | 28.8 / 0.2 / 1.5 | 33.3 |
| C: WOOF with pushes, no EC | 233 | 1,902 | 1,825 / 50.2 / 27.1 | 57.6 / 0.0 / 7.3 | 76.4 |

<!-- SUMMARY:END -->

## Reading the results

**Why EC helps here.** In this network a pull costs a round trip of 130 to 280 ms, and a node asks each peer for
one chunk at a time. Getting 64 chunks from four peers therefore takes about 16 rounds, some 3 s, which is what
arm A measures. EC halves the chunks a node needs, so it halves the rounds. That alone accounts for the 42 to
44% gain two and three hops away from the aggregator.

**The first hop gains more, for a reason tied to the topology.** The aggregator pushes each of its 64 chunks to
two of its four peers, so each peer receives 32 chunks unasked. Without EC that is half the proof, and the peer
pulls the other half one chunk per round. With 32 data chunks it is the whole proof: the four peers of the
aggregator rebuilt it in 0.4 s, without one request. With five or six peers per node they would receive 26 or
21 chunks by push and pull the rest, still far fewer than without EC.

**Suppression follows from speed.** An aggregator skips its turn only if its node already holds a verified
aggregate that covers its own. The turns are 600 ms apart. Without EC no node had a verified aggregate that early,
so nearly every aggregator published (3.5 per slot). With EC 47% of the nodes did, and 2.2 were published.
Gossipsub and WOOF with pushes reached 1.7 and 1.8.

**Loss hurts every transport, and the aggregates hurt the blocks.** With 1% loss blocks themselves arrived late:
the median node applied a block 2.4 s into the slot on arm A against 0.7 s without loss, and the attestation
deadline is at 3 s. Attestations then fragment, aggregates carry fewer signatures (a median of 17 of 20), and
validator clients miss aggregation duties. Arms that finish their aggregates sooner leave the links free for the
next block: blocks arrived at 1.9 s with EC and 1.6 s on gossipsub, and 0.5 duties were missed per slot with EC
against 0.9 without.

**Pushes without EC are the fastest Waggle variant on a clean network and the most fragile.** A push phase of
250 ms delivers nearly everything when nothing is lost, at twice the bytes (3.1 MB per aggregate against 1.7 MB,
from chunks pushed to nodes that already hold them). With 1% loss the pushes no longer arrive within the phase
and the node pulls 64 chunks as arm A does.

**What EC costs.** Nothing in bytes on the pull path: a node takes 32 chunks of twice the size. The aggregator
pushes twice the bytes (64 coded chunks to two peers is four times the proof instead of twice), which its peers
then do not have to pull. About 1.5 ms of CPU per node and slot. The wire types are unchanged; the limit of a
chunk and of a message is larger (32,769 bytes for a chunk of the largest proof at k=32, against 16,384).

## Limitations

- **Laptop scale.** Ten nodes, four peers each, three hops at most, on one Apple M4 Pro (14 cores, 16 GB Docker
  VM). pq-devnet-2 has 182 nodes. More hops would lengthen every curve, and the first-hop effect would weigh less.
- **Emulated network.** Fixed per-node delays, independent 1% loss, token-bucket rate caps. No congestion from
  other traffic, no correlated loss, no geography.
- **One topology and one set of parameters.** The gain at the first hop depends on four peers, `PUSH_PEERS` 2 and
  32 data chunks lining up, as explained above. Other degrees were not run.
- **Fewer chunks versus any chunks.** With `MAX_REQUESTS_PER_PEER` 1, needing half the chunks halves the pull
  rounds. A plain transport that requests two chunks per peer would also halve them. The main sweep does not
  separate the two effects.
- **Small committees.** 20 validators per committee, proofs of about 163 kB. The devnet's proofs are nearer
  300 kB. Larger proofs make each chunk larger, not more numerous.
- **Scenarios are cumulative and always in the same order**, in one network per run. Scenario (iii) includes the
  1% loss of scenario (ii). The first run of B32 was restarted once after a script edit broke it.
- **Withholders spare their own aggregates**, and are placed so that every other node has exactly one among its
  four peers. An adversary would do worse.
- **Loss degrades the chain itself**, as described above. The arms stay comparable, as all of them get the same
  network, but the figures of scenarios (ii) and (iii) are those of a chain whose blocks are late.
- **Gossipsub bytes** are only known from the wire counters, which include every other topic.
- **Prysm only**, from one host, three runs of 30 slots per scenario. The medians of the three runs of an arm
  agree within 8% for the whole proof of an aggregate. For the first verified aggregate of a slot they agree within
  13%, except for WAP + EC without loss (0.62, 0.81 and 0.71 s): its median falls on the step between the peers of
  the aggregator and the nodes behind them.
- **The erasure coding is an experiment**, not a specification: the code matrix is the default of
  `github.com/klauspost/reedsolomon` v1.14.2, and a network cannot mix nodes with and without `--woof-ec`.

## Implementation notes

- The coding lives in `beacon-chain/core/pq/proof_chunks_coding.go:39` (switch), `:106` (encode) and `:136`
  (rebuild). The data is the proof length on 4 bytes, the proof, and zeros up to 32 equal chunks. The root is
  the same Merkle root, over the 64 coded chunks.
- A node rebuilds the proof from exactly 32 held chunks, codes it again from scratch, and compares the root with
  the signed one. An aggregator that commits to anything but the coding of a proof is rejected by every node,
  whichever chunks it holds. `beacon-chain/core/pq/proof_chunks_coding_test.go:262` covers ten such cases.
- The engine rebuilds at 32 chunks (`beacon-chain/p2p/woof/dissemination.go:26`), requests no more than it needs
  (`beacon-chain/p2p/woof/dissemination.go:136`), and holds all 64 once validation does not reject the aggregate
  (`beacon-chain/p2p/woof/woof.go:454`).
- The validator client takes the flags too (`validator/node/proof_chunks.go:14`): it signs the header, which
  holds the root.
- With the flag off, chunks, roots and messages are those of the base commit, checked against values taken from
  it (`beacon-chain/core/pq/proof_chunks_coding_test.go:120`).
- Tests pass with `go test` for `beacon-chain/core/pq`, `beacon-chain/p2p/woof` (also with the race detector),
  `beacon-chain/node`, `validator/node`, the `cmd` packages, and the aggregate tests of `beacon-chain/p2p`. Under Bazel, `//beacon-chain/core/pq:go_default_test`
  passes and `//cmd/beacon-chain` builds with the static analyzers. Two Bazel failures exist on the base branch
  and were left alone: `monitoring/telemetry/testing/BUILD.bazel:3` lacks `testonly`, which blocks the tests of
  `beacon-chain/p2p/woof`, and `validator/client/service.go:39` fails the struct layout analyzer, which blocks
  the validator targets.

## Reproducing

See [README.md](README.md) for the setup. The runs of this report:

```sh
export DOCKER_HOST=unix://$HOME/.orbstack/run/docker.sock
export PKG=/path/to/ethereum-package            # branch pq at a2ad4ea, with kurtosis/ethereum-package-kurtosis-1.18.patch
export OUT=$PWD/../ec-experiment-out/sweep LOG_LEVEL=debug

ec-experiment/scripts/run.sh D run1
ec-experiment/scripts/run.sh C run1
ec-experiment/scripts/run.sh A run1
FIRST=1 RUNS=1 ec-experiment/scripts/sweep.sh B32
FIRST=2 RUNS=1 ec-experiment/scripts/sweep.sh A B32 C D
FIRST=3 RUNS=1 ec-experiment/scripts/sweep.sh B32 A D C

uv run --with matplotlib python3 ec-experiment/scripts/analyze.py "$OUT" ec-experiment/data --figure
```

## Files in `data/`

| File | One row per |
|---|---|
| `aggregates.csv` | published aggregate and receiving node: header, whole proof and verified latencies, hops, chunks held |
| `coverage.csv` | run, slot and node that did not publish: when it first held a verified aggregate of the slot |
| `publications.csv` | aggregate handed to the transport: slot, node, signers, proof size |
| `duties.csv` | aggregation duty: published, suppressed as already covered, or not served |
| `slots.csv` | run and slot: aggregates published and suppressed, duties missed |
| `counters.csv` | run, scenario and node: bytes and messages by kind, chunks, timeouts, coding CPU, wire bytes |
| `blocks.csv` | run, slot and node: when the node applied the block of the slot |
| `summary.md` | the tables of this report, as generated |
