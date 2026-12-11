# Erasure coded proof chunks for WOOF aggregates: does it help, and does it beat gossipsub?

Experiments of 2026-12-11 on the local branch `pq-devnet-2-wap-ec`, based on `origin/pq-devnet-2-wap` (624aa1ee9e).
Harness and commands: [README.md](README.md). Raw CSVs: [data/](data/).

This is the second version of this report. The first one found that erasure coding (EC) helps the announce-and-pull
transport a lot and that it still loses to gossipsub. A review of that result, with an independent read by Codex,
found that both conclusions measured one parameter of the transport rather than erasure coding. The first sweep is
still here (arms A, B32, B48, C, D, A2, C32). The arms added since carry a `w64` suffix.

## Answer

**As specified, on the four-peer network of the brief: no, no pull variant beat gossipsub. With one parameter
changed: yes. With erasure coding the announce-and-pull transport then ties gossipsub on a clean network for 40%
fewer bytes per aggregate, and beats it by a fifth under loss for the same bytes. The push profile with erasure
coding is faster than gossipsub in both, for more bytes.** With nine peers per node, which is nearer to how either
transport would run, the coded push profile beats gossipsub on time and on bytes at once.

| A node holds a verified aggregate of the slot: median / 95th percentile, seconds | (i) latency, jitter and bandwidth | (ii) + 1% loss | (iii) + 20% withholders | MB per aggregate, (i) | Runs |
|---|---:|---:|---:|---:|---:|
| **Gossipsub** | 0.56 / 0.94 | 1.52 / 2.40 | not applicable | 2.66 | 3 |
| **Announce and pull (WAP)** | | | | | |
| No EC, as specified | 2.93 / 4.19 | 3.71 / 5.07 | 5.00 / 7.29 | 1.70 | 3 |
| EC, as specified | 0.71 / 2.51 | 1.71 / 2.94 | 1.73 / 4.09 | 1.60 | 3 |
| No EC, limit lifted | 0.69 / 0.98 | 1.55 / 2.20 | 1.97 / 3.07 | 1.64 | 1 |
| EC, limit lifted | 0.56 / 0.93 | 1.21 / 1.88 | 1.45 / 2.72 | 1.58 | 3 |
| **Pushes for 250 ms, then pulls** | | | | | |
| No EC, as specified | 0.71 / 1.00 | 3.07 / 4.14 | 3.98 / 5.73 | 3.10 | 3 |
| EC, as specified | 0.37 / 0.48 | 1.47 / 2.33 | 1.54 / 3.19 | 3.92 | 1 |
| No EC, limit lifted | 0.62 / 0.78 | 1.57 / 2.18 | 1.80 / 2.90 | 3.44 | 1 |
| EC, limit lifted | 0.37 / 0.46 | 1.22 / 1.86 | 1.34 / 2.57 | 3.97 | 1 |

Time after the first aggregator of the slot published, over the nodes that did not publish. "As specified": one
chunk requested from a peer at a time. "Limit lifted": `--woof-max-requests-per-peer=64`. MB per aggregate: bytes on
the aggregate topic summed over the ten nodes, for a proof of 0.16 MB that nine nodes need. Ten nodes, four peers each.

What was missing, and what changes:

1. **The pull is stop-and-wait.** A node asks a peer for one chunk at a time (`MAX_REQUESTS_PER_PEER` = 1,
   `beacon-chain/p2p/woof/woof.go:125`, enforced at `beacon-chain/p2p/woof/dissemination.go:195`). With four peers
   and round trips of 130 to 280 ms that is about 20 chunks per second, 0.4 to 0.8 Mbit/s on links of 50 Mbit/s.
   Everything the first sweep measured on the pull path was this limit. Erasure coding looked good because it
   halves the number of rounds, and it still lost to gossipsub because half of far too many rounds is still too many.
   Details in [What was missing](#what-was-missing-one-chunk-per-peer-and-round-trip).
2. **With the limit lifted** (`--woof-max-requests-per-peer=64`, a hidden flag this branch already had, no code
   change), plain chunks on WAP go from 2.9 s to 0.7 s at the median on a clean network. That is the whole gap to
   gossipsub but for 0.1 s.
3. **Erasure coding is then worth less than the first version said**:
   19% at the median on a clean network and 22 to 26% with loss or withholders on WAP (41% and 22 to 26% on the push profile),
   not 54 to 76%. It is still what separates WOOF from gossipsub: without it both profiles tie gossipsub at best,
   with it each is ahead somewhere. It also means fewer aggregates, because
   more nodes hold one before the next aggregator's turn: where the votes of a slot do not split, 1.44 per slot
   against 1.70 without coding on WAP, and 1.00 against 1.54 on the push profile (gossipsub: 1.55).
4. **Bytes.** Gossipsub's bytes on the aggregate topic are now measured, from its own traffic telemetry: 2.66 MB
   per aggregate summed over the ten nodes, 16.5 copies of the proof received where 9 would be one per node. WAP
   sends 1.6 MB with or without coding. The push profile sends 3.4 to 4.0 MB: it buys its speed with duplicates.
   With loss gossipsub delivers fewer copies and WAP repeats some chunks: 1.9 MB each.
5. **Half of what WOOF downloads is thrown away.** A node checks whether an aggregate adds signers to what it
   holds only after it has pulled and rebuilt the whole proof (`beacon-chain/sync/validate_aggregate_proof.go:142`),
   although the header it gets with the first chunk says so (`beacon-chain/sync/woof_pq.go:169` does not check).
   With loss, 48 to 63% of the proofs a node downloaded were then ignored as already covered, in every WOOF arm.
   This is not fixed here. It is the largest saving left, and gossipsub cannot have it.
6. **The four-peer topology is the worst case for point 1.** WOOF has no mesh: a node pulls from every topic
   peer, so its pull rate is peers times requests per peer. With nine peers per node (one run
   per arm) the limit costs less: WAP + EC as specified took 0.82 s at the median, against 2.2 s behind the
   first hop with four peers. Gossipsub gets faster on a clean network (0.38 s against 0.51 s for WAP + EC with the
   limit lifted) and costs 7 times the bytes (11.5 MB per aggregate against 1.6 MB). With loss the coded pull is
   40% ahead of it (0.68 s against 1.13 s). Pushes + EC are then ahead of gossipsub on time and on bytes
   at once (0.31 s and 4.7 MB). See [Nine peers per node](#nine-peers-per-node).

What this does not show: more than ten nodes, more than three hops, more than one committee per slot. The arms
with the limit lifted have one run of 30 slots per scenario each, except WAP + EC, which has 3, against three for gossipsub. See [Limitations](#limitations).

## The figure

![Time for a node to hold a verified aggregate of the slot, with and without erasure coding, and on gossipsub](data/ec-vs-no-ec-vs-gossipsub.png)

Each curve is the share of (slot, node) pairs where the node holds a verified aggregate proof of the slot's
committee, against the time since the first aggregator of the slot published. Nodes that published an aggregate
of the slot themselves are left out, and a slot where nobody published counts as never held. Blue is without
erasure coding, orange with, green is gossipsub, the same curve in both rows. Dashed curves are the transport as
specified, solid ones with no limit on the chunks requested from a peer at a time. The grey line is where the next
slot starts.

This measure is the same on every transport: gossipsub drops an aggregate that another one already covers, so it
cannot be compared per aggregate. It does not say how many signers the aggregate covers, which differs between the
arms under loss: see [Reading the results](#reading-the-results).

## What was missing: one chunk per peer and round trip

The WOOF engine asks a peer for a chunk only while fewer than `MAX_REQUESTS_PER_PEER` requests to that peer are
outstanding for the aggregate (`beacon-chain/p2p/woof/dissemination.go:195`). The value is 1
(`beacon-chain/p2p/woof/woof.go:125`), as in the WOOF implementation that ships with go-waggle. In the push
profile a node pulls only what the pushes missed, so the limit costs little. The announce-and-pull profile sets
`PUSH_PHASE` to 0: only the aggregator pushes, each chunk to two peers, and every other chunk is pulled, one per
peer and round trip.

Four things show it:

- **Counters.** In arm A every pulled chunk was its own request of 68 bytes: 448 requests for 448 pulled chunks
  per aggregate, the other 128 of the 576 being the aggregator's pushes. In arm B32, 161 requests for 160 chunks.
- **Arithmetic.** Four peers, one chunk each per round trip of 204 ms at the median: about 20 chunks per second.
  Plain chunks are 2.55 kB, so 0.4 Mbit/s. Coded chunks are 5.1 kB, so 0.8 Mbit/s. The links carry 50.
- **Chunk arrival times** of the first aggregate of slot 12, in ms after its publication:

  | Node | Hops | First chunk | 16th chunk | Last needed chunk |
  |---|---:|---:|---:|---:|
  | **WAP + EC as specified** (arm B32, run 1) | | | | |
  | Four peers of the aggregator | 1 | 100 to 116 | 195 to 282 | 340 to 477 |
  | Four nodes behind them | 2 | 346 to 493 | 1,218 to 2,032 | 1,893 to 2,938 |
  | The last node | 3 | 625 | 1,495 | 2,460 |
  | **WAP + EC, limit lifted** (arm B32w64, run 1) | | | | |
  | Four peers of the aggregator | 1 | 120 to 131 | 262 to 375 | 442 to 628 |
  | Four nodes behind them | 2 | 389 to 492 | 449 to 550 | 583 to 680 |
  | The last node | 3 | 757 | 884 | 1,073 |

  The peers of the aggregator get their 32 chunks from its pushes in both. Behind them, a chunk arrives every 50
  to 60 ms for two seconds as specified, and all 32 arrive within 0.2 to 0.3 s with the limit lifted.
- **Coding did not change the schedule.** Two hops from the aggregator, the 32nd chunk arrived at a median of
  2,244 ms without coding and the last needed chunk at 2,245 ms with it. Coding stops there. Plain chunks need 32
  more, and got them at 3,991 ms.

With the limit lifted the nodes sent 30 requests per aggregate instead of 161, each for 5 chunks on average.
A hop then costs a pull about what it costs gossipsub: the first chunk reaches the next hop some 300 ms after it
reached the one before (115, 430 and 705 ms at one, two and three hops, with or without the limit), and the whole
proof follows within a quarter of a second, where gossipsub's whole proof takes 381, 672 and 893 ms. Pulling pays
two more one-way delays per hop than pushing, and gets them back by not waiting for the whole proof before it
moves on: at the first hop gossipsub's proof took 273 ms more than the propagation delay, from a 1 Gbit/s node as
from a 50 Mbit/s one, which is the pace of one QUIC connection and not of the link.

## What was compared

| Arm | Transport | Source | Flags |
|---|---|---|---|
| A | WOOF over Waggle, announce and pull (`PUSH_PHASE` 0, `REQUEST_DELAY` 0), 64 plain chunks | `pq-devnet-2-wap-ec` at 9e02ed825a | none |
| B32 | The same, with erasure coding: any 32 of the 64 chunks rebuild the proof | the same image as A | `--woof-ec --woof-ec-data-chunks=32` on the beacon node and the validator client |
| C | WOOF with pushes (`PUSH_PHASE` 250 ms, `REQUEST_DELAY` 100 ms), 64 plain chunks | `pq-devnet-2-waggle-ec` at 1551f7e24b: `origin/pq-devnet-2-waggle` with the same commit on top, EC off | none |
| D | Gossipsub, the whole proof in one message | `origin/pq-devnet-2` at 57b95556fb, unchanged | none |

Arms A and C run the same code and differ only in the two profile constants of `beacon-chain/p2p/woof/woof.go:120`.
Three runs per arm, 30 slots per scenario and run, on 2026-12-11 between 00:27 and 05:23 UTC, the arms interleaved.

The other arms each run the image of the arm they vary, with one more flag on the beacon nodes:

| Arm | What it is | Flag | Runs (UTC) |
|---|---|---|---|
| A2 | Arm A with two chunks requested from a peer at a time | `--woof-max-requests-per-peer=2` | 1 (05:23) |
| C32 | Arm C with erasure coding, 32 data chunks | `--woof-ec --woof-ec-data-chunks=32` | 1 (05:49) |
| B48 | Arm B32 with 48 data chunks | `--woof-ec-data-chunks=48` | 1 (06:15) |
| B32w64 | Arm B32 without the request limit | `--woof-max-requests-per-peer=64` | 3 (07:13, 10:35, 11:01) |
| C32w64 | Arm C32 without the request limit | the same | 1 (07:39) |
| Aw64 | Arm A without the request limit | the same | 1 (08:05) |
| Cw64 | Arm C without the request limit | the same | 1 (08:31) |

An aggregate has 64 chunks, so 64 requests per peer is no limit. The flag is hidden and exists for this
experiment. The nine-peer runs (arms D, B32, B32w64 and C32w64, one run each, 08:57 to 10:35 UTC) are in their
own section.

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
The same graph is applied by node index in every arm and run. The nine-peer runs cut nothing.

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
- Header received, whole proof rebuilt, proof verified, and the arrival of each chunk: from the `pq` telemetry
  events of every node (`--telemetry-events=pq`), which all three branches already emit. No event was dropped
  in any run.
- Bytes on the aggregate topic, chunks received, request timeouts and Reed-Solomon CPU on WOOF: from the `woof_*`
  and `pq_proof_chunk_coding_duration_seconds` counters this branch adds, read at the edges of each scenario window.
- Bytes on the aggregate topic on gossipsub: the payloads and copies of its `pq.aggregate_traffic` events, in
  100 ms buckets, summed between the same instants. They leave out the framing and control messages of gossipsub,
  where the WOOF counters include its announcements and requests.
- Signers: the number of attestations a published aggregate covers, of the 20 of its committee.
- Bytes on the wire: the `tc` counters of the shaped class of every node. They count every beacon-to-beacon byte,
  blocks and attestations included. They are read node after node over a few seconds, so they are less exact
  than the counters above.

## Results

Four peers per node. The tables of the nine-peer runs are in [data/nine-peers/summary.md](data/nine-peers/summary.md).

<!-- SUMMARY:BEGIN (generated by scripts/analyze.py, see data/summary.md) -->
### Every arm at a glance

Times in ms as p50 / p95. A slot where no aggregate was published counts as never held. Signers: the mean number of
attestations a published aggregate covers, of the 20 of its committee. Bytes on the aggregate topic: per published
aggregate, summed over the ten nodes, and per node and slot, which also counts how many aggregates a slot needs.
WOOF: chunks, announcements and requests as encoded. Gossipsub: the payloads of the topic, from its traffic telemetry.

| Scenario | Arm | Runs | Node holds a verified aggregate of the slot | Whole proof of an aggregate at a node | Published per slot | Suppressed per slot | Signers per aggregate, of 20 | kB per aggregate on the topic | kB per node and slot on the topic | Request timeouts per aggregate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (i) latency, jitter and bandwidth | A: WAP, no EC | 3 | 2,927 / 4,192 | 3,321 / 4,707 | 3.49 | 0.51 | 19.3 | 1,704 | 595 | 0.0 |
| (i) latency, jitter and bandwidth | A2: WAP, no EC, 2 requests per peer | 1 | 2,013 / 2,540 | 1,972 / 2,676 | 3.33 | 0.67 | 19.8 | 1,685 | 562 | 0.0 |
| (i) latency, jitter and bandwidth | Aw64: WAP, no EC, 64 requests per peer | 1 | 693 / 979 | 681 / 984 | 1.87 | 2.13 | 17.8 | 1,637 | 306 | 0.1 |
| (i) latency, jitter and bandwidth | B32: WAP + EC, k=32 | 3 | 712 / 2,511 | 1,913 / 2,635 | 2.20 | 1.80 | 18.9 | 1,600 | 352 | 0.3 |
| (i) latency, jitter and bandwidth | B32w64: WAP + EC, k=32, 64 requests per peer | 3 | 562 / 934 | 565 / 961 | 1.58 | 2.42 | 17.8 | 1,575 | 249 | 0.0 |
| (i) latency, jitter and bandwidth | B48: WAP + EC, k=48 | 1 | 1,850 / 3,025 | 2,646 / 3,751 | 3.30 | 0.70 | 18.7 | 1,651 | 545 | 0.3 |
| (i) latency, jitter and bandwidth | C: WOOF with pushes, no EC | 3 | 710 / 1,001 | 713 / 1,019 | 1.82 | 2.18 | 18.2 | 3,099 | 565 | 0.0 |
| (i) latency, jitter and bandwidth | Cw64: WOOF with pushes, no EC, 64 requests per peer | 1 | 619 / 776 | 629 / 790 | 1.67 | 2.33 | 18.6 | 3,444 | 574 | 0.0 |
| (i) latency, jitter and bandwidth | C32: WOOF with pushes + EC, k=32 | 1 | 370 / 477 | 359 / 469 | 1.07 | 2.93 | 19.5 | 3,916 | 418 | 0.0 |
| (i) latency, jitter and bandwidth | C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 368 / 464 | 368 / 459 | 1.47 | 2.53 | 15.1 | 3,966 | 582 | 0.0 |
| (i) latency, jitter and bandwidth | D: gossipsub, whole proof | 3 | 563 / 941 | 545 / 938 | 1.68 | 2.32 | 17.9 | 2,664 | 447 | n/a |
| (ii) + 1% loss | A: WAP, no EC | 3 | 3,706 / 5,071 | 4,089 / 5,721 | 2.51 | 0.54 | 13.8 | 1,706 | 428 | 27.0 |
| (ii) + 1% loss | A2: WAP, no EC, 2 requests per peer | 1 | 2,569 / 3,411 | 2,665 / 3,557 | 2.37 | 0.47 | 13.5 | 1,698 | 402 | 35.1 |
| (ii) + 1% loss | Aw64: WAP, no EC, 64 requests per peer | 1 | 1,552 / 2,204 | 1,802 / 2,586 | 2.63 | 0.83 | 16.5 | 1,938 | 510 | 138.1 |
| (ii) + 1% loss | B32: WAP + EC, k=32 | 3 | 1,710 / 2,935 | 2,338 / 3,561 | 2.57 | 0.91 | 16.3 | 1,727 | 443 | 12.1 |
| (ii) + 1% loss | B32w64: WAP + EC, k=32, 64 requests per peer | 3 | 1,207 / 1,878 | 1,341 / 2,233 | 2.37 | 1.38 | 16.9 | 1,893 | 448 | 33.0 |
| (ii) + 1% loss | B48: WAP + EC, k=48 | 1 | 2,759 / 4,224 | 3,320 / 4,736 | 2.77 | 0.40 | 15.5 | 1,667 | 461 | 21.5 |
| (ii) + 1% loss | C: WOOF with pushes, no EC | 3 | 3,074 / 4,141 | 3,143 / 4,431 | 2.66 | 0.57 | 14.6 | 2,100 | 558 | 21.4 |
| (ii) + 1% loss | Cw64: WOOF with pushes, no EC, 64 requests per peer | 1 | 1,567 / 2,181 | 1,754 / 2,512 | 2.67 | 0.97 | 17.6 | 2,336 | 623 | 104.8 |
| (ii) + 1% loss | C32: WOOF with pushes + EC, k=32 | 1 | 1,473 / 2,332 | 1,713 / 2,792 | 2.47 | 1.23 | 15.5 | 2,278 | 562 | 8.6 |
| (ii) + 1% loss | C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 1,217 / 1,857 | 1,300 / 2,195 | 2.10 | 1.43 | 17.4 | 2,422 | 509 | 24.8 |
| (ii) + 1% loss | D: gossipsub, whole proof | 3 | 1,522 / 2,397 | 1,503 / 2,825 | 2.72 | 1.19 | 18.2 | 1,934 | 526 | n/a |
| (iii) + 20% withholders | A: WAP, no EC | 3 | 4,997 / 7,290 | 5,521 / 8,257 | 2.70 | 0.36 | 13.1 | 1,708 | 461 | 97.7 |
| (iii) + 20% withholders | A2: WAP, no EC, 2 requests per peer | 1 | 3,468 / 4,673 | 3,672 / 4,961 | 2.40 | 0.43 | 14.1 | 1,700 | 408 | 114.7 |
| (iii) + 20% withholders | Aw64: WAP, no EC, 64 requests per peer | 1 | 1,966 / 3,066 | 2,191 / 3,668 | 2.90 | 0.63 | 16.4 | 1,921 | 557 | 347.5 |
| (iii) + 20% withholders | B32: WAP + EC, k=32 | 3 | 1,732 / 4,090 | 2,676 / 5,081 | 2.49 | 0.81 | 15.6 | 1,677 | 417 | 33.3 |
| (iii) + 20% withholders | B32w64: WAP + EC, k=32, 64 requests per peer | 3 | 1,448 / 2,719 | 1,632 / 3,792 | 2.57 | 1.06 | 16.5 | 1,804 | 463 | 139.9 |
| (iii) + 20% withholders | B48: WAP + EC, k=48 | 1 | 3,220 / 5,665 | 3,970 / 7,062 | 2.70 | 0.47 | 13.2 | 1,653 | 446 | 69.0 |
| (iii) + 20% withholders | C: WOOF with pushes, no EC | 3 | 3,981 / 5,726 | 4,372 / 6,485 | 2.59 | 0.28 | 13.7 | 1,902 | 492 | 76.4 |
| (iii) + 20% withholders | Cw64: WOOF with pushes, no EC, 64 requests per peer | 1 | 1,801 / 2,904 | 2,079 / 3,370 | 2.73 | 0.67 | 15.0 | 2,058 | 563 | 263.5 |
| (iii) + 20% withholders | C32: WOOF with pushes + EC, k=32 | 1 | 1,545 / 3,187 | 2,115 / 4,213 | 2.77 | 0.77 | 16.7 | 1,991 | 551 | 30.2 |
| (iii) + 20% withholders | C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 1,339 / 2,574 | 1,503 / 3,467 | 2.47 | 1.10 | 16.0 | 2,085 | 514 | 96.0 |

### Scenario (i) latency, jitter and bandwidth

Per aggregate and node: latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over
(aggregate, receiving node) pairs. Header and whole proof: the pairs where it arrived. Verified: the pairs
whose node verified the proof, which a node skips for an aggregate another one already covers. On gossipsub the
header and the proof arrive together, and a node does not forward an aggregate it holds a covering one for,
so some pairs never get it.

| Arm | Runs | Aggregates | Pairs | Header | Whole proof | Whole proof, p50 of each run | Never got the proof | Verified pairs | Verified | Chunks held when rebuilt, mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 3 | 314 | 2826 | 371 / 709 / 748 | 3,321 / 4,707 / 4,841 | 3,312 / 3,311 / 3,325 | 0 (0.0%) | 668 | 2,523 / 4,259 / 4,758 | 64.0 |
| A2: WAP, no EC, 2 requests per peer | 1 | 100 | 900 | 372 / 706 / 749 | 1,972 / 2,676 / 2,796 | 1,972 | 0 (0.0%) | 204 | 1,741 / 2,537 / 2,700 | 64.0 |
| Aw64: WAP, no EC, 64 requests per peer | 1 | 56 | 504 | 368 / 707 / 740 | 681 / 984 / 1,078 | 681 | 0 (0.0%) | 324 | 684 / 985 / 1,081 | 64.0 |
| B32: WAP + EC, k=32 | 3 | 198 | 1782 | 383 / 711 / 754 | 1,913 / 2,635 / 2,854 | 1,908 / 1,941 / 1,902 | 0 (0.0%) | 815 | 519 / 2,549 / 2,704 | 32.0 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 3 | 142 | 1278 | 377 / 714 / 749 | 565 / 961 / 1,086 | 574 / 553 / 569 | 0 (0.0%) | 976 | 560 / 946 / 1,030 | 32.0 |
| B48: WAP + EC, k=48 | 1 | 99 | 891 | 379 / 719 / 761 | 2,646 / 3,751 / 3,926 | 2,646 | 0 (0.0%) | 262 | 1,633 / 3,318 / 3,826 | 48.0 |
| C: WOOF with pushes, no EC | 3 | 164 | 1476 | 156 / 263 / 310 | 713 / 1,019 / 1,196 | 713 / 709 / 722 | 0 (0.0%) | 907 | 713 / 999 / 1,143 | 64.0 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 1 | 50 | 450 | 161 / 268 / 328 | 629 / 790 / 895 | 629 | 0 (0.0%) | 290 | 613 / 771 / 842 | 64.0 |
| C32: WOOF with pushes + EC, k=32 | 1 | 32 | 288 | 144 / 259 / 286 | 359 / 469 / 512 | 359 | 0 (0.0%) | 278 | 369 / 475 / 522 | 32.0 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 44 | 396 | 161 / 259 / 289 | 368 / 459 / 497 | 368 | 0 (0.0%) | 396 | 376 / 467 / 505 | 32.0 |
| D: gossipsub, whole proof | 3 | 151 | 1359 | 545 / 938 / 1,121 | 545 / 938 / 1,121 | 532 / 530 / 571 | 124 (9.1%) | 960 | 536 / 899 / 1,078 | n/a |

The same latency to the whole proof, by the number of hops between the aggregator and the node, as p50 / p95 in ms:

| Arm | 1 hop | 2 hops | 3 hops |
|---|---:|---:|---:|
| A: WAP, no EC | 2,433 / 2,829 | 3,991 / 4,728 | 4,166 / 4,839 |
| A2: WAP, no EC, 2 requests per peer | 1,620 / 1,868 | 2,288 / 2,693 | 2,425 / 2,815 |
| Aw64: WAP, no EC, 64 requests per peer | 626 / 860 | 683 / 816 | 977 / 1,092 |
| B32: WAP + EC, k=32 | 423 / 628 | 2,246 / 2,655 | 2,429 / 2,839 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 425 / 623 | 628 / 753 | 941 / 1,132 |
| B48: WAP + EC, k=48 | 1,559 / 1,894 | 3,154 / 3,794 | 3,287 / 3,893 |
| C: WOOF with pushes, no EC | 585 / 866 | 750 / 1,034 | 892 / 1,133 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 568 / 767 | 630 / 823 | 702 / 1,006 |
| C32: WOOF with pushes + EC, k=32 | 330 / 416 | 371 / 480 | 443 / 506 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 343 / 411 | 382 / 451 | 438 / 498 |
| D: gossipsub, whole proof | 381 / 583 | 672 / 884 | 893 / 1,240 |

Per slot (one committee, four aggregators staggered by 600 ms): aggregates published, and the time until a node
that did not publish holds a verified aggregate of the slot, in ms after the first publication of the slot.
This is what the figure plots. Votes not split: the slots whose first aggregate covers every member of the
committee, where one aggregate is enough.

| Arm | Slots | Published per slot, mean | Published per slot, votes not split (slots) | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | Node holds a verified aggregate, p50 / p95 / p99 | p50 of each run | Never | Every node holds one, p50 / p95 | Block applied, s into the slot, p50 / p90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 90 | 3.49 | 3.60 (72) | 0 / 0 / 4 / 38 / 48 | 0.51 | 0.00 | 2,927 / 4,192 / 4,689 | 2,943 / 2,927 / 2,900 | 0 of 586 | 4,014 / 4,713 | 0.73 / 1.09 |
| A2: WAP, no EC, 2 requests per peer | 30 | 3.33 | 3.44 (25) | 0 / 0 / 2 / 16 / 12 | 0.67 | 0.00 | 2,013 / 2,540 / 2,700 | 2,013 | 0 of 200 | 2,500 / 2,709 | 0.75 / 1.16 |
| Aw64: WAP, no EC, 64 requests per peer | 30 | 1.87 | 1.70 (20) | 0 / 7 / 20 / 3 / 0 | 2.13 | 0.00 | 693 / 979 / 1,043 | 693 | 0 of 244 | 968 / 1,080 | 0.71 / 1.04 |
| B32: WAP + EC, k=32 | 90 | 2.20 | 2.18 (71) | 0 / 8 / 58 / 22 / 2 | 1.80 | 0.00 | 712 / 2,511 / 2,640 | 622 / 806 / 706 | 0 of 702 | 2,394 / 2,656 | 0.71 / 1.10 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 90 | 1.58 | 1.44 (63) | 0 / 42 / 44 / 4 / 0 | 2.42 | 0.00 | 562 / 934 / 1,058 | 579 / 550 / 559 | 0 of 758 | 912 / 1,083 | 0.67 / 1.01 |
| B48: WAP + EC, k=48 | 30 | 3.30 | 3.38 (21) | 0 / 0 / 1 / 19 / 10 | 0.70 | 0.00 | 1,850 / 3,025 / 3,261 | 1,850 | 0 of 201 | 2,827 / 3,262 | 0.72 / 1.12 |
| C: WOOF with pushes, no EC | 90 | 1.82 | 1.70 (67) | 0 / 24 / 58 / 8 / 0 | 2.18 | 0.00 | 710 / 1,001 / 1,140 | 730 / 705 / 702 | 0 of 736 | 916 / 1,136 | 0.72 / 1.09 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 30 | 1.67 | 1.54 (24) | 0 / 12 / 16 / 2 / 0 | 2.33 | 0.00 | 619 / 776 / 853 | 619 | 0 of 250 | 733 / 841 | 0.72 / 1.10 |
| C32: WOOF with pushes + EC, k=32 | 30 | 1.07 | 1.03 (29) | 0 / 28 / 2 / 0 / 0 | 2.93 | 0.00 | 370 / 477 / 523 | 370 | 0 of 268 | 454 / 529 | 0.68 / 1.02 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 30 | 1.47 | 1.00 (20) | 0 / 21 / 6 / 1 / 2 | 2.53 | 0.00 | 368 / 464 / 512 | 368 | 0 of 256 | 438 / 525 | 0.68 / 1.01 |
| D: gossipsub, whole proof | 90 | 1.68 | 1.55 (67) | 0 / 36 / 47 / 7 / 0 | 2.32 | 0.00 | 563 / 941 / 1,091 | 541 / 549 / 596 | 0 of 749 | 895 / 1,093 | 0.68 / 1.03 |

Bytes per node and per slot: messages on the aggregate topic (WOOF: chunks, announcements and requests as encoded,
gossipsub: the payloads of the topic), and every beacon-to-beacon byte on the wire, all protocols and topics:

| Arm | Sent: chunks | Sent: announcements | Sent: requests | Received: chunks | Sent total, mean (max node) | Wire sent, mean (max node) | Wire received, mean | Request timeouts per slot | RS encode / decode CPU per slot, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 569,095 | 14,821 | 10,629 | 569,095 | 594,545 (726,586) | 1,400,917 (1,598,412) | 1,401,958 | 0.009 | n/a / n/a |
| A2: WAP, no EC, 2 requests per peer | 544,582 | 9,598 | 7,583 | 544,582 | 561,763 (718,265) | 1,353,567 (1,506,540) | 1,353,275 | 0.000 | n/a / n/a |
| Aw64: WAP, no EC, 64 requests per peer | 303,056 | 1,918 | 576 | 303,056 | 305,550 (467,671) | 1,033,278 (1,228,472) | 1,032,132 | 0.010 | n/a / n/a |
| B32: WAP + EC, k=32 | 346,635 | 3,029 | 2,404 | 346,635 | 352,068 (423,290) | 1,084,530 (1,230,107) | 1,085,421 | 0.066 | 1.031 / 0.498 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 246,963 | 1,281 | 320 | 246,963 | 248,564 (461,576) | 982,054 (1,229,717) | 981,228 | 0.000 | 0.786 / 0.254 |
| B48: WAP + EC, k=48 | 528,489 | 9,605 | 6,824 | 528,489 | 544,917 (641,452) | 1,337,176 (1,473,056) | 1,335,203 | 0.113 | 0.726 / 0.642 |
| C: WOOF with pushes, no EC | 560,965 | 2,861 | 914 | 560,965 | 564,741 (619,520) | 1,335,583 (1,524,875) | 1,335,681 | 0.000 | n/a / n/a |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 570,935 | 2,570 | 471 | 570,935 | 573,976 (615,358) | 1,348,453 (1,432,591) | 1,349,476 | 0.000 | n/a / n/a |
| C32: WOOF with pushes + EC, k=32 | 416,626 | 885 | 144 | 416,626 | 417,654 (463,072) | 1,154,788 (1,215,367) | 1,154,742 | 0.000 | 0.613 / 0.178 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 580,303 | 1,177 | 196 | 580,303 | 581,676 (630,603) | 1,345,371 (1,454,892) | 1,345,523 | 0.000 | 0.733 / 0.203 |
| D: gossipsub, whole proof | n/a | n/a | n/a | n/a | 446,961 (523,021) | 1,194,112 (1,359,957) | 1,195,525 | n/a | n/a / n/a |

Per published aggregate, summed over the ten nodes: bytes on the aggregate topic, chunks a node received
(new before it rebuilt the proof / new after / already held), and request timeouts:

| Arm | Aggregates | kB per aggregate | of which chunks / announcements / requests, kB | Chunks received per node: kept / surplus / duplicate | Request timeouts per aggregate |
|---|---:|---:|---:|---:|---:|
| A: WAP, no EC | 314 | 1,704 | 1,631 / 42.5 / 30.5 | 57.6 / 0.0 / 0.0 | 0.0 |
| A2: WAP, no EC, 2 requests per peer | 100 | 1,685 | 1,634 / 28.8 / 22.7 | 57.6 / 0.0 / 0.0 | 0.0 |
| Aw64: WAP, no EC, 64 requests per peer | 56 | 1,637 | 1,624 / 10.3 / 3.1 | 57.6 / 0.0 / 0.0 | 0.1 |
| B32: WAP + EC, k=32 | 198 | 1,600 | 1,576 / 13.8 / 10.9 | 28.8 / 0.0 / 0.1 | 0.3 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 142 | 1,575 | 1,565 / 8.1 / 2.0 | 28.8 / 0.0 / 0.2 | 0.0 |
| B48: WAP + EC, k=48 | 99 | 1,651 | 1,601 / 29.1 / 20.7 | 43.2 / 0.0 / 0.0 | 0.3 |
| C: WOOF with pushes, no EC | 164 | 3,099 | 3,078 / 15.7 / 5.0 | 57.6 / 0.0 / 52.2 | 0.0 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 50 | 3,444 | 3,426 / 15.4 / 2.8 | 57.6 / 0.0 / 64.8 | 0.0 |
| C32: WOOF with pushes + EC, k=32 | 32 | 3,916 | 3,906 / 8.3 / 1.3 | 28.8 / 1.4 / 42.6 | 0.0 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 44 | 3,966 | 3,957 / 8.0 / 1.3 | 28.8 / 1.5 / 44.9 | 0.0 |
| D: gossipsub, whole proof | 151 | 2,664 | whole proofs | 16.5 copies of the proof received in all, 9 would be one per other node | n/a |

### Scenario (ii) + 1% loss

Per aggregate and node: latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over
(aggregate, receiving node) pairs. Header and whole proof: the pairs where it arrived. Verified: the pairs
whose node verified the proof, which a node skips for an aggregate another one already covers. On gossipsub the
header and the proof arrive together, and a node does not forward an aggregate it holds a covering one for,
so some pairs never get it.

| Arm | Runs | Aggregates | Pairs | Header | Whole proof | Whole proof, p50 of each run | Never got the proof | Verified pairs | Verified | Chunks held when rebuilt, mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 3 | 226 | 2034 | 381 / 739 / 838 | 4,089 / 5,721 / 6,276 | 4,035 / 4,136 / 4,075 | 0 (0.0%) | 939 | 3,553 / 5,281 / 5,896 | 64.0 |
| A2: WAP, no EC, 2 requests per peer | 1 | 71 | 639 | 384 / 729 / 859 | 2,665 / 3,557 / 4,061 | 2,665 | 0 (0.0%) | 337 | 2,574 / 3,465 / 3,934 | 64.0 |
| Aw64: WAP, no EC, 64 requests per peer | 1 | 79 | 711 | 405 / 867 / 1,131 | 1,802 / 2,586 / 2,987 | 1,802 | 0 (0.0%) | 262 | 1,543 / 2,211 / 2,568 | 64.0 |
| B32: WAP + EC, k=32 | 3 | 231 | 2079 | 393 / 769 / 1,023 | 2,338 / 3,561 / 3,988 | 2,268 / 2,370 / 2,352 | 0 (0.0%) | 865 | 1,481 / 3,360 / 3,986 | 32.0 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 3 | 213 | 1917 | 398 / 843 / 1,084 | 1,341 / 2,233 / 2,690 | 1,316 / 1,370 / 1,341 | 0 (0.0%) | 896 | 1,218 / 1,937 / 2,530 | 32.0 |
| B48: WAP + EC, k=48 | 1 | 83 | 747 | 399 / 770 / 864 | 3,320 / 4,736 / 5,437 | 3,320 | 0 (0.0%) | 278 | 2,328 / 4,283 / 4,937 | 48.0 |
| C: WOOF with pushes, no EC | 3 | 239 | 2151 | 175 / 314 / 398 | 3,143 / 4,431 / 4,867 | 3,208 / 3,121 / 3,102 | 0 (0.0%) | 936 | 2,978 / 4,136 / 4,592 | 64.0 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 1 | 80 | 720 | 178 / 331 / 416 | 1,754 / 2,512 / 2,849 | 1,754 | 0 (0.0%) | 293 | 1,560 / 2,332 / 2,577 | 64.0 |
| C32: WOOF with pushes + EC, k=32 | 1 | 74 | 666 | 170 / 296 / 353 | 1,713 / 2,792 / 3,447 | 1,713 | 0 (0.0%) | 334 | 1,280 / 2,537 / 2,925 | 32.0 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 63 | 567 | 186 / 330 / 395 | 1,300 / 2,195 / 2,949 | 1,300 | 0 (0.0%) | 295 | 1,200 / 1,700 / 2,130 | 32.0 |
| D: gossipsub, whole proof | 3 | 245 | 2205 | 1,503 / 2,825 / 3,469 | 1,503 / 2,825 / 3,469 | 1,528 / 1,502 / 1,497 | 390 (17.7%) | 833 | 1,322 / 2,429 / 2,823 | n/a |

The same latency to the whole proof, by the number of hops between the aggregator and the node, as p50 / p95 in ms:

| Arm | 1 hop | 2 hops | 3 hops |
|---|---:|---:|---:|
| A: WAP, no EC | 3,172 / 3,950 | 4,754 / 5,885 | 4,980 / 6,063 |
| A2: WAP, no EC, 2 requests per peer | 2,302 / 3,026 | 2,890 / 3,718 | 3,085 / 4,014 |
| Aw64: WAP, no EC, 64 requests per peer | 1,639 / 2,368 | 1,849 / 2,589 | 2,117 / 2,646 |
| B32: WAP + EC, k=32 | 1,257 / 1,870 | 2,781 / 3,684 | 3,031 / 3,883 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 1,129 / 1,675 | 1,488 / 2,390 | 1,843 / 2,707 |
| B48: WAP + EC, k=48 | 2,152 / 2,885 | 3,735 / 5,068 | 3,969 / 5,198 |
| C: WOOF with pushes, no EC | 2,695 / 3,435 | 3,534 / 4,595 | 3,799 / 4,723 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 1,547 / 2,370 | 1,831 / 2,488 | 2,128 / 2,818 |
| C32: WOOF with pushes + EC, k=32 | 1,092 / 1,591 | 2,122 / 2,808 | 2,375 / 3,268 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1,032 / 1,507 | 1,467 / 2,427 | 1,686 / 2,338 |
| D: gossipsub, whole proof | 1,119 / 1,853 | 2,026 / 2,875 | 2,730 / 3,817 |

Per slot (one committee, four aggregators staggered by 600 ms): aggregates published, and the time until a node
that did not publish holds a verified aggregate of the slot, in ms after the first publication of the slot.
This is what the figure plots. Votes not split: the slots whose first aggregate covers every member of the
committee, where one aggregate is enough.

| Arm | Slots | Published per slot, mean | Published per slot, votes not split (slots) | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | Node holds a verified aggregate, p50 / p95 / p99 | p50 of each run | Never | Every node holds one, p50 / p95 | Block applied, s into the slot, p50 / p90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 90 | 2.51 | 3.17 (6) | 0 / 10 / 37 / 30 / 13 | 0.54 | 0.94 | 3,706 / 5,071 / 5,692 | 3,739 / 3,704 / 3,669 | 0 of 677 | 4,924 / 5,813 | 2.44 / 3.85 |
| A2: WAP, no EC, 2 requests per peer | 30 | 2.37 | 3.50 (2) | 1 / 5 / 9 / 12 / 3 | 0.47 | 1.17 | 2,569 / 3,411 / 3,557 | 2,569 | 10 of 231 | 3,273 / 3,547 | 2.27 / 3.75 |
| Aw64: WAP, no EC, 64 requests per peer | 30 | 2.63 | 3.00 (4) | 0 / 2 / 11 / 13 / 4 | 0.83 | 0.53 | 1,552 / 2,204 / 2,455 | 1,552 | 0 of 221 | 1,915 / 2,528 | 2.00 / 3.10 |
| B32: WAP + EC, k=32 | 90 | 2.57 | 2.67 (18) | 0 / 13 / 25 / 40 / 12 | 0.91 | 0.52 | 1,710 / 2,935 / 3,215 | 1,700 / 1,661 / 1,883 | 0 of 672 | 2,818 / 3,244 | 1.95 / 3.22 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 90 | 2.37 | 2.32 (31) | 0 / 7 / 47 / 32 / 4 | 1.38 | 0.26 | 1,207 / 1,878 / 2,153 | 1,173 / 1,231 / 1,241 | 0 of 688 | 1,719 / 2,193 | 1.82 / 3.01 |
| B48: WAP + EC, k=48 | 30 | 2.77 | 3.33 (3) | 0 / 2 / 8 / 15 / 5 | 0.40 | 0.83 | 2,759 / 4,224 / 4,629 | 2,759 | 0 of 218 | 4,032 / 4,841 | 2.17 / 3.44 |
| C: WOOF with pushes, no EC | 90 | 2.66 | 3.50 (6) | 0 / 5 / 37 / 32 / 16 | 0.57 | 0.78 | 3,074 / 4,141 / 4,554 | 3,201 / 3,041 / 3,019 | 0 of 663 | 3,880 / 4,688 | 2.33 / 3.73 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 30 | 2.67 | 3.12 (8) | 0 / 3 / 11 / 9 / 7 | 0.97 | 0.37 | 1,567 / 2,181 / 2,504 | 1,567 | 0 of 220 | 2,062 / 2,741 | 1.98 / 3.13 |
| C32: WOOF with pushes + EC, k=32 | 30 | 2.47 | 2.40 (5) | 0 / 1 / 15 / 13 / 1 | 1.23 | 0.30 | 1,473 / 2,332 / 2,622 | 1,473 | 0 of 227 | 2,183 / 2,657 | 1.77 / 3.04 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 30 | 2.10 | 2.00 (10) | 0 / 9 / 11 / 8 / 2 | 1.43 | 0.47 | 1,217 / 1,857 / 2,159 | 1,217 | 0 of 237 | 1,589 / 2,133 | 1.83 / 3.02 |
| D: gossipsub, whole proof | 90 | 2.72 | 2.73 (52) | 0 / 3 / 37 / 32 / 18 | 1.19 | 0.09 | 1,522 / 2,397 / 2,763 | 1,538 / 1,542 / 1,508 | 0 of 656 | 2,224 / 2,797 | 1.64 / 2.62 |

Bytes per node and per slot: messages on the aggregate topic (WOOF: chunks, announcements and requests as encoded,
gossipsub: the payloads of the topic), and every beacon-to-beacon byte on the wire, all protocols and topics:

| Arm | Sent: chunks | Sent: announcements | Sent: requests | Received: chunks | Sent total, mean (max node) | Wire sent, mean (max node) | Wire received, mean | Request timeouts per slot | RS encode / decode CPU per slot, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 407,877 | 12,687 | 7,844 | 407,877 | 428,408 (548,174) | 1,193,765 (1,338,999) | 1,194,068 | 6.772 | n/a / n/a |
| A2: WAP, no EC, 2 requests per peer | 387,396 | 8,638 | 5,709 | 387,396 | 401,744 (539,423) | 1,142,241 (1,271,754) | 1,141,702 | 8.317 | n/a / n/a |
| Aw64: WAP, no EC, 64 requests per peer | 501,217 | 6,553 | 2,523 | 501,217 | 510,293 (691,148) | 1,273,549 (1,496,838) | 1,272,908 | 36.373 | n/a / n/a |
| B32: WAP + EC, k=32 | 433,868 | 6,216 | 3,268 | 433,868 | 443,353 (543,148) | 1,173,526 (1,348,514) | 1,172,184 | 3.104 | 1.208 / 0.543 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 441,694 | 4,793 | 1,462 | 441,694 | 447,949 (703,765) | 1,176,281 (1,521,008) | 1,175,093 | 7.808 | 0.978 / 0.318 |
| B48: WAP + EC, k=48 | 445,280 | 10,152 | 5,889 | 445,280 | 461,321 (585,174) | 1,230,689 (1,460,517) | 1,232,279 | 5.960 | 0.697 / 0.580 |
| C: WOOF with pushes, no EC | 539,726 | 12,230 | 5,777 | 539,726 | 557,733 (680,573) | 1,333,035 (1,487,039) | 1,332,960 | 5.682 | n/a / n/a |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 612,332 | 7,974 | 2,519 | 612,332 | 622,825 (753,747) | 1,390,102 (1,595,336) | 1,389,350 | 27.947 | n/a / n/a |
| C32: WOOF with pushes + EC, k=32 | 553,803 | 6,087 | 2,066 | 553,803 | 561,955 (622,220) | 1,289,868 (1,471,985) | 1,290,941 | 2.110 | 1.091 / 0.400 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 502,535 | 4,925 | 1,145 | 502,535 | 508,605 (611,408) | 1,241,112 (1,429,704) | 1,241,392 | 5.217 | 1.044 / 0.267 |
| D: gossipsub, whole proof | n/a | n/a | n/a | n/a | 526,408 (591,210) | 1,249,268 (1,358,510) | 1,249,867 | n/a | n/a / n/a |

Per published aggregate, summed over the ten nodes: bytes on the aggregate topic, chunks a node received
(new before it rebuilt the proof / new after / already held), and request timeouts:

| Arm | Aggregates | kB per aggregate | of which chunks / announcements / requests, kB | Chunks received per node: kept / surplus / duplicate | Request timeouts per aggregate |
|---|---:|---:|---:|---:|---:|
| A: WAP, no EC | 226 | 1,706 | 1,624 / 50.5 / 31.2 | 57.6 / 0.0 / 0.4 | 27.0 |
| A2: WAP, no EC, 2 requests per peer | 71 | 1,698 | 1,637 / 36.5 / 24.1 | 57.6 / 0.0 / 1.1 | 35.1 |
| Aw64: WAP, no EC, 64 requests per peer | 79 | 1,938 | 1,903 / 24.9 / 9.6 | 57.6 / 0.0 / 10.3 | 138.1 |
| B32: WAP + EC, k=32 | 231 | 1,727 | 1,690 / 24.2 / 12.7 | 28.8 / 0.3 / 2.2 | 12.1 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 213 | 1,893 | 1,866 / 20.3 / 6.2 | 28.8 / 0.4 / 5.7 | 33.0 |
| B48: WAP + EC, k=48 | 83 | 1,667 | 1,609 / 36.7 / 21.3 | 43.2 / 0.0 / 0.5 | 21.5 |
| C: WOOF with pushes, no EC | 239 | 2,100 | 2,032 / 46.1 / 21.8 | 57.6 / 0.0 / 14.4 | 21.4 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 80 | 2,336 | 2,296 / 29.9 / 9.4 | 57.6 / 0.0 / 23.5 | 104.8 |
| C32: WOOF with pushes + EC, k=32 | 74 | 2,278 | 2,245 / 24.7 / 8.4 | 28.8 / 0.5 / 12.6 | 8.6 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 63 | 2,422 | 2,393 / 23.5 / 5.5 | 28.8 / 0.4 / 15.2 | 24.8 |
| D: gossipsub, whole proof | 245 | 1,934 | whole proofs | 12.0 copies of the proof received in all, 9 would be one per other node | n/a |

### Scenario (iii) + 20% withholders

Per aggregate and node: latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over
(aggregate, receiving node) pairs. Header and whole proof: the pairs where it arrived. Verified: the pairs
whose node verified the proof, which a node skips for an aggregate another one already covers. On gossipsub the
header and the proof arrive together, and a node does not forward an aggregate it holds a covering one for,
so some pairs never get it.

| Arm | Runs | Aggregates | Pairs | Header | Whole proof | Whole proof, p50 of each run | Never got the proof | Verified pairs | Verified | Chunks held when rebuilt, mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 3 | 243 | 2187 | 385 / 795 / 975 | 5,521 / 8,257 / 9,032 | 5,492 / 5,509 / 5,549 | 0 (0.0%) | 988 | 5,064 / 7,672 / 8,461 | 64.0 |
| A2: WAP, no EC, 2 requests per peer | 1 | 72 | 648 | 384 / 808 / 1,064 | 3,672 / 4,961 / 5,500 | 3,672 | 0 (0.0%) | 288 | 3,454 / 4,755 / 5,120 | 64.0 |
| Aw64: WAP, no EC, 64 requests per peer | 1 | 87 | 783 | 413 / 1,079 / 1,463 | 2,191 / 3,668 / 4,058 | 2,191 | 0 (0.0%) | 260 | 1,779 / 2,983 / 3,342 | 64.0 |
| B32: WAP + EC, k=32 | 3 | 224 | 2016 | 391 / 881 / 1,478 | 2,676 / 5,081 / 5,962 | 2,641 / 2,732 / 2,668 | 0 (0.0%) | 865 | 1,531 / 4,485 / 5,523 | 32.0 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 3 | 231 | 2079 | 399 / 941 / 1,452 | 1,632 / 3,792 / 4,438 | 1,580 / 1,650 / 1,672 | 0 (0.0%) | 919 | 1,326 / 3,110 / 3,883 | 32.0 |
| B48: WAP + EC, k=48 | 1 | 81 | 729 | 394 / 857 / 1,085 | 3,970 / 7,062 / 8,084 | 3,970 | 0 (0.0%) | 328 | 3,294 / 6,316 / 7,109 | 48.0 |
| C: WOOF with pushes, no EC | 3 | 233 | 2097 | 172 / 379 / 579 | 4,372 / 6,485 / 7,365 | 4,394 / 4,321 / 4,405 | 0 (0.0%) | 940 | 3,918 / 5,944 / 6,792 | 64.0 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 1 | 82 | 738 | 179 / 380 / 648 | 2,079 / 3,370 / 3,855 | 2,079 | 0 (0.0%) | 337 | 1,878 / 3,058 / 3,823 | 64.0 |
| C32: WOOF with pushes + EC, k=32 | 1 | 83 | 747 | 165 / 350 / 473 | 2,115 / 4,213 / 4,920 | 2,115 | 0 (0.0%) | 281 | 1,270 / 3,631 / 4,171 | 32.0 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 74 | 666 | 184 / 343 / 536 | 1,503 / 3,467 / 4,064 | 1,503 | 0 (0.0%) | 303 | 1,291 / 3,052 / 4,056 | 32.0 |

The same latency to the whole proof, by the number of hops between the aggregator and the node, as p50 / p95 in ms:

| Arm | 1 hop | 2 hops | 3 hops |
|---|---:|---:|---:|
| A: WAP, no EC | 4,672 / 6,003 | 6,680 / 8,434 | 7,066 / 8,833 |
| A2: WAP, no EC, 2 requests per peer | 3,144 / 4,228 | 4,018 / 5,087 | 4,417 / 5,496 |
| Aw64: WAP, no EC, 64 requests per peer | 1,842 / 3,030 | 2,478 / 3,687 | 3,166 / 3,973 |
| B32: WAP + EC, k=32 | 1,324 / 1,957 | 3,848 / 5,216 | 4,271 / 5,944 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 1,237 / 2,000 | 2,236 / 3,584 | 3,584 / 4,669 |
| B48: WAP + EC, k=48 | 2,963 / 4,503 | 5,220 / 7,528 | 5,888 / 7,584 |
| C: WOOF with pushes, no EC | 3,514 / 5,186 | 4,993 / 6,761 | 5,573 / 7,211 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 1,748 / 2,736 | 2,258 / 3,419 | 2,900 / 3,786 |
| C32: WOOF with pushes + EC, k=32 | 1,109 / 1,765 | 3,079 / 4,285 | 3,618 / 5,336 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1,100 / 1,758 | 2,049 / 3,339 | 3,070 / 4,191 |

Per slot (one committee, four aggregators staggered by 600 ms): aggregates published, and the time until a node
that did not publish holds a verified aggregate of the slot, in ms after the first publication of the slot.
This is what the figure plots. Votes not split: the slots whose first aggregate covers every member of the
committee, where one aggregate is enough.

| Arm | Slots | Published per slot, mean | Published per slot, votes not split (slots) | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | Node holds a verified aggregate, p50 / p95 / p99 | p50 of each run | Never | Every node holds one, p50 / p95 | Block applied, s into the slot, p50 / p90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 90 | 2.70 | n/a | 0 / 7 / 24 / 48 / 11 | 0.36 | 0.94 | 4,997 / 7,290 / 7,889 | 5,116 / 4,888 / 4,892 | 0 of 662 | 7,085 / 8,040 | 2.59 / 4.01 |
| A2: WAP, no EC, 2 requests per peer | 30 | 2.40 | 4.00 (1) | 0 / 7 / 8 / 11 / 4 | 0.43 | 1.17 | 3,468 / 4,673 / 5,114 | 3,468 | 0 of 228 | 4,491 / 5,296 | 2.44 / 3.67 |
| Aw64: WAP, no EC, 64 requests per peer | 30 | 2.90 | 3.50 (2) | 0 / 1 / 9 / 12 / 8 | 0.63 | 0.47 | 1,966 / 3,066 / 3,422 | 1,966 | 0 of 214 | 2,818 / 3,539 | 2.19 / 3.26 |
| B32: WAP + EC, k=32 | 90 | 2.49 | 2.44 (9) | 1 / 9 / 36 / 33 / 11 | 0.81 | 0.70 | 1,732 / 4,090 / 4,736 | 1,721 / 1,767 / 1,734 | 10 of 679 | 3,886 / 4,756 | 2.15 / 3.34 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 90 | 2.57 | 2.65 (17) | 0 / 5 / 40 / 34 / 11 | 1.06 | 0.38 | 1,448 / 2,719 / 3,249 | 1,426 / 1,425 / 1,469 | 0 of 669 | 2,325 / 3,293 | 2.04 / 3.04 |
| B48: WAP + EC, k=48 | 30 | 2.70 | n/a | 1 / 2 / 7 / 15 / 5 | 0.47 | 0.83 | 3,220 / 5,665 / 7,039 | 3,220 | 10 of 219 | 5,193 / 7,054 | 2.51 / 3.90 |
| C: WOOF with pushes, no EC | 90 | 2.59 | 4.00 (1) | 0 / 12 / 29 / 33 / 16 | 0.28 | 1.13 | 3,981 / 5,726 / 6,444 | 4,065 / 4,010 / 3,938 | 0 of 674 | 5,502 / 6,488 | 2.49 / 3.83 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 30 | 2.73 | 3.00 (1) | 0 / 1 / 11 / 13 / 5 | 0.67 | 0.60 | 1,801 / 2,904 / 3,320 | 1,801 | 0 of 220 | 2,711 / 3,278 | 2.25 / 3.41 |
| C32: WOOF with pushes + EC, k=32 | 30 | 2.77 | 3.25 (4) | 0 / 2 / 9 / 13 / 6 | 0.77 | 0.47 | 1,545 / 3,187 / 3,836 | 1,545 | 0 of 218 | 3,012 / 3,860 | 2.05 / 3.15 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 30 | 2.47 | 2.50 (2) | 0 / 3 / 13 / 11 / 3 | 1.10 | 0.43 | 1,339 / 2,574 / 3,113 | 1,339 | 0 of 226 | 2,232 / 3,133 | 2.09 / 3.15 |

Bytes per node and per slot: messages on the aggregate topic (WOOF: chunks, announcements and requests as encoded,
gossipsub: the payloads of the topic), and every beacon-to-beacon byte on the wire, all protocols and topics:

| Arm | Sent: chunks | Sent: announcements | Sent: requests | Received: chunks | Sent total, mean (max node) | Wire sent, mean (max node) | Wire received, mean | Request timeouts per slot | RS encode / decode CPU per slot, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP, no EC | 436,241 | 15,161 | 9,668 | 436,241 | 461,070 (679,257) | 1,258,383 (1,564,150) | 1,258,484 | 26.383 | n/a / n/a |
| A2: WAP, no EC, 2 requests per peer | 391,449 | 9,689 | 6,756 | 391,449 | 407,895 (626,659) | 1,169,927 (1,397,684) | 1,169,841 | 27.527 | n/a / n/a |
| Aw64: WAP, no EC, 64 requests per peer | 545,167 | 7,434 | 4,389 | 545,167 | 556,990 (866,727) | 1,321,037 (1,652,621) | 1,320,748 | 100.770 | n/a / n/a |
| B32: WAP + EC, k=32 | 407,721 | 6,147 | 3,449 | 407,721 | 417,317 (573,288) | 1,152,265 (1,402,852) | 1,152,563 | 8.294 | 1.187 / 0.569 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 455,114 | 5,377 | 2,469 | 455,114 | 462,960 (740,672) | 1,184,777 (1,519,736) | 1,183,896 | 35.897 | 1.111 / 0.450 |
| B48: WAP + EC, k=48 | 428,798 | 10,811 | 6,576 | 428,798 | 446,184 (605,772) | 1,217,362 (1,433,843) | 1,217,257 | 18.630 | 0.677 / 0.597 |
| C: WOOF with pushes, no EC | 472,412 | 13,003 | 7,007 | 472,412 | 492,422 (720,058) | 1,265,433 (1,565,231) | 1,264,723 | 19.787 | n/a / n/a |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 550,313 | 8,160 | 4,083 | 550,313 | 562,557 (830,400) | 1,329,933 (1,625,680) | 1,330,946 | 72.030 | n/a / n/a |
| C32: WOOF with pushes + EC, k=32 | 540,865 | 7,039 | 2,842 | 540,865 | 550,746 (778,229) | 1,291,307 (1,595,552) | 1,290,373 | 8.353 | 1.227 / 0.474 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 506,369 | 5,836 | 2,087 | 506,369 | 514,292 (711,247) | 1,245,732 (1,432,658) | 1,246,505 | 23.673 | 1.061 / 0.375 |

Per published aggregate, summed over the ten nodes: bytes on the aggregate topic, chunks a node received
(new before it rebuilt the proof / new after / already held), and request timeouts:

| Arm | Aggregates | kB per aggregate | of which chunks / announcements / requests, kB | Chunks received per node: kept / surplus / duplicate | Request timeouts per aggregate |
|---|---:|---:|---:|---:|---:|
| A: WAP, no EC | 243 | 1,708 | 1,616 / 56.2 / 35.8 | 57.6 / 0.0 / 0.5 | 97.7 |
| A2: WAP, no EC, 2 requests per peer | 72 | 1,700 | 1,631 / 40.4 / 28.2 | 57.6 / 0.0 / 1.1 | 114.7 |
| Aw64: WAP, no EC, 64 requests per peer | 87 | 1,921 | 1,880 / 25.6 / 15.1 | 57.6 / 0.0 / 9.7 | 347.5 |
| B32: WAP + EC, k=32 | 224 | 1,677 | 1,638 / 24.7 / 13.9 | 28.8 / 0.2 / 1.5 | 33.3 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 231 | 1,804 | 1,773 / 21.0 / 9.6 | 28.8 / 0.4 / 3.9 | 139.9 |
| B48: WAP + EC, k=48 | 81 | 1,653 | 1,588 / 40.0 / 24.4 | 43.2 / 0.0 / 0.4 | 69.0 |
| C: WOOF with pushes, no EC | 233 | 1,902 | 1,825 / 50.2 / 27.1 | 57.6 / 0.0 / 7.3 | 76.4 |
| Cw64: WOOF with pushes, no EC, 64 requests per peer | 82 | 2,058 | 2,013 / 29.9 / 14.9 | 57.6 / 0.0 / 14.1 | 263.5 |
| C32: WOOF with pushes + EC, k=32 | 83 | 1,991 | 1,955 / 25.4 / 10.3 | 28.8 / 0.3 / 7.2 | 30.2 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 74 | 2,085 | 2,053 / 23.7 / 8.5 | 28.8 / 0.5 / 8.8 | 96.0 |
<!-- SUMMARY:END -->

## Reading the results

**As specified, pulling is the bottleneck, not the proof.** See
[What was missing](#what-was-missing-one-chunk-per-peer-and-round-trip). The first chunk reaches a node one hop
further about 300 ms later on WAP in every variant (115, 430 and 705 ms at one, two and three hops): an
announcement interval of 50 ms and three one-way delays. What differs is how long the rest takes: two seconds
at one chunk per peer and round trip, a quarter of a second without the limit.

**Why erasure coding looked better than it is.** With one request per peer, halving the chunks a node needs halves
the rounds, and the aggregator's pushes (64 coded chunks to two of four peers each) happen to hand each of its
peers exactly the 32 chunks that rebuild the proof. Both effects are large when a round costs 200 ms and a node
gets four chunks per round. With the limit lifted the rounds are gone for plain chunks too. What is left of the
coding is the first hop (the peers of the aggregator had the proof in 425 ms against 626 ms without
it), the freedom to take any 32 chunks from whoever answers first, which shows under loss and with withholders,
and fewer aggregates per slot.

**Why coding needs fewer aggregates.** An aggregator skips its turn only if its node already holds a
verified aggregate that covers its own, and the turns are 600 ms apart. Coding gets more nodes there in time.
In the slots whose first aggregate covered all 20 signers, where one aggregate is enough, WAP with the limit
lifted published 1.44 aggregates per slot with coding and 1.70 without, gossipsub 1.55, and the push profile
1.00 with coding and 1.54 without. The bytes per aggregate are the same with and without coding on WAP (1.6 MB),
since a node stops at 32 chunks of twice the size. Slots where the votes split (a quarter of them, see
[Limitations](#limitations)) need two aggregates whatever the transport, so averages over all slots carry that noise.

**The push profile is fast because it does not wait.** A node forwards each chunk as it gets it during the push
phase, so the first chunk reaches the second and third hop 85 and 60 ms after the hop before (109, 194 and
254 ms), where a pull needs 300 ms and gossipsub the whole proof. With coding a node needs any 32 of the chunks
that are moving and every node had the proof within half a second. It pays in duplicates: for every chunk a node
kept it received 1.6 more that it did not need, and the aggregate cost 4.0 MB against 2.7 MB on gossipsub and
1.6 MB on WAP. Per slot it costs about what gossipsub does when the votes do not split, since one aggregate of
4.0 MB then replaces 1.55 of 2.7 MB. The averages over all slots of its two runs (1.07 and 1.47 aggregates)
differ only by their slots with split votes, 1 and 10 of 30.

**Loss: the scarce thing is the window of a connection, and coding spends it better.** With 1% loss and 200 ms
round trips a loss-based congestion control holds a connection to about 0.6 Mbit/s in steady state (the usual
estimate, 1.22 packets per round trip divided by the square root of the loss rate), so a 163 kB proof over one
connection takes seconds: 1.5 s at the median on gossipsub against 0.5 s without loss. A node that pulls
any 32 chunks from four peers at once uses four windows, and does not wait for a chunk stuck behind a
retransmission on one of them. That is the 21% WAP + EC gains on gossipsub. It is also less than
coding could give, for two reasons the review pointed out. Waggle carries a topic on one ordered stream per peer,
so a lost packet delays every chunk behind it on that stream and coding only helps across peers, never within
one. And the request deadline of a chunk is 0.5 to 1 s (`beacon-chain/p2p/woof/dissemination.go:164`,
`beacon-chain/p2p/woof/state.go:143`), with no memory of which peer was slow.

**Withholders show the scheduler's limits.** A node that announces and never serves costs every request sent to
it a full deadline. With the limit lifted a node can send it all 32 requests at once: timeouts went from 33 to
140 per aggregate with coding, and to 347 without. The latency still improved
(1.4 s against 1.7 s at the median, 2.7 s against 4.1 s at the 95th percentile),
because the other peers answer in one round. A scheduler that spreads requests over the peers and prefers those
that answered would do better: the engine remembers timeouts per chunk index
(`beacon-chain/p2p/woof/dissemination.go:199`), which means nothing when any index will do.

**Under loss the arms do not carry the same load, and gossipsub's aggregates are better.** The measure of the
figure is the first verified aggregate, whatever it covers. Without loss an aggregate covered 15 to 20 of the 20
signers on average, depending on how many slots of the run had split votes, with no pattern across the arms. With 1% loss it
covered 18.2 on gossipsub, 16.9 on WAP + EC with the limit lifted (17.4 on the push profile
with coding), and 13.8 on WAP as specified. Late blocks are the likely reason: with loss they reached the median
node 1.5 s after the first node applied them on gossipsub, 1.7 to 1.9 s on the arms with the limit lifted,
and 2.3 s on WAP as specified. Validator clients also left more aggregation duties unserved
(0.3 to 0.5 per slot against 0.1). The blocks travel by gossipsub in every arm, are the same size,
and leave their proposer at the same time, so the difference comes from what the aggregate transport does to
the links they share. The first version said the aggregates of the slot before were still in flight. That cannot be all of it: WAP + EC with the limit lifted
finishes its aggregates sooner than gossipsub and its blocks are still 0.2 s later. The cause is not
isolated. One candidate is the next point.

**WOOF downloads aggregates it then ignores.** Share of the (aggregate, node) pairs where the node pulled the
whole proof, rebuilt it, and then ignored it as already covered by what it held:

| | (i) | (ii) + 1% loss | (iii) + withholders |
|---|---:|---:|---:|
| WAP, no EC, as specified | 76% | 54% | 55% |
| WAP + EC, as specified | 54% | 58% | 57% |
| WAP, no EC, limit lifted | 36% | 63% | 67% |
| WAP + EC, limit lifted | 24% | 53% | 56% |
| Pushes + EC, limit lifted | 0% | 48% | 55% |
| Gossipsub: received and ignored | 20% | 45% | |
| Gossipsub: never received | 9% | 18% | |

Gossipsub cannot refuse a message it is being sent, but it does not forward one it ignores. WOOF could refuse
before it pulls: the signed header that comes with the first chunk holds the aggregation bits, and the pool check
that ends in "already covered" needs nothing else (`beacon-chain/sync/validate_aggregate_proof.go:142`). The
header validation does not run it (`beacon-chain/sync/woof_pq.go:169`). With loss about half of the proofs
every WOOF arm pulled were of this kind. They are the aggregates of the later aggregators, so they move late in
the slot, on the connections the next block needs.

**What erasure coding costs.** Nothing in bytes on the pull path. The aggregator pushes twice the bytes (64 coded
chunks to two peers is four times the proof instead of twice), which its peers then do not pull. About 1.5 ms of
Reed-Solomon coding per node and slot, measured around the encoder and decoder calls only: the Merkle tree a node
builds again after decoding is not in that figure. The wire types are unchanged. The limit of a chunk and of a
message is larger (32,769 bytes for a chunk of the largest proof at k=32, against 16,384), and so is the deadline
of a request sent before any chunk is held, which is computed from that limit (1,024 ms against 762 ms).

## Nine peers per node

A sensitivity check, one run per arm: every node linked to the nine others (`OFFSETS="1 2 3 4 5"`), with the same
delays, rates, loss and withholders. Every node is then one hop from the aggregator. Gossipsub runs with the mesh
it would have on a real network (8 peers wanted, 9 at hand), and WOOF uses all nine peers, as it uses every topic
peer it has.

| Nine peers per node: median / 95th percentile, seconds | (i) latency, jitter and bandwidth | (ii) + 1% loss | (iii) + 20% withholders | MB per aggregate, (i) / (ii) | kB per node and slot, (i) / (ii) | Aggregates per slot, (i) / (ii) |
|---|---:|---:|---:|---:|---:|---:|
| Gossipsub | 0.38 / 0.50 | 1.13 / 1.69 | not applicable | 11.47 / 5.07 | 1,185 / 1,047 | 1.03 / 2.07 |
| WAP + EC, as specified | 0.82 / 0.93 | 1.08 / 1.40 | 1.36 / 2.09 | 1.60 / 1.70 | 304 / 397 | 1.90 / 2.33 |
| WAP + EC, limit lifted | 0.51 / 0.64 | 0.68 / 0.89 | 0.90 / 1.92 | 1.60 / 1.89 | 186 / 316 | 1.17 / 1.67 |
| Pushes + EC, limit lifted | 0.31 / 0.37 | 0.55 / 0.80 | 0.63 / 1.32 | 4.73 / 3.33 | 473 / 444 | 1.00 / 1.33 |

- **Gossipsub gets faster and much more expensive.** The publisher's mesh is nearly every node, so one push
  reaches almost everyone: 0.38 s at the median. Each node then also gets the proof from its own mesh peers:
  70 copies per aggregate where 9 would do, 11.5 MB against 2.7 MB with four peers.
  Telling peers not to send what a node already holds (IDONTWANT) saves nothing when every node receives it at the
  same moment. With loss the copies are slow enough for some to be cancelled: 31 copies, 5.1 MB.
- **The request limit costs less, and still costs.** With nine peers a node pulls nine chunks per round: WAP + EC
  as specified took 0.82 s, where nodes behind the first hop took 2.2 s with four peers. The aggregator's pushes
  now hand each peer 14 chunks, not 32, so no node rebuilds without pulling. With the limit lifted it took 0.51 s.
- **On a clean network gossipsub keeps a lead of 0.13 s** over WAP + EC with the limit lifted, for
  7 times the bytes. A pull needs an announcement and a request where a push needs neither. An aggregator
  that pushed 32 coded chunks to each of its peers would close most of that gap, and would send what a gossipsub
  publisher sends.
- **With loss the coded pull is far ahead**: 0.68 s against 1.13 s at the median, 0.89 s against 1.69 s at
  the 95th percentile, with 1.9 MB against 5.1 MB. A node takes any 32 chunks from nine connections, so a
  loss on one of them hardly matters. Even as specified, WAP + EC was level with gossipsub there (1.08 s and 1.40 s).
- **Pushes + EC are ahead of gossipsub on time and on bytes at once**: 0.31 s against 0.38 s at the median on a clean
  network and 0.55 s against 1.13 s with loss, for 4.7 MB against 11.5 MB per aggregate (3.3 MB against
  5.1 MB with loss). Without loss 1.00 aggregates were published per slot.
- **No vote split in these runs**: every aggregate covered all 20 signers, with or without loss. Blocks reach
  every node in one hop.

## Independent review

Codex (`codex exec`, read-only, in a disposable worktree of this branch) was given the code, the harness, the CSVs
and the raw output of every run, and asked to form its own view before reading this report. Nothing was written
by it: the fingerprints of the repository, the worktree and the data were identical before and after.

It reached the main finding on its own: "these runs demonstrate a slow WAP configuration, not a general limit of
coding". Where it disagreed with the first version, and what this version does about it:

| Its point | Here |
|---|---|
| The report underplays how strongly the chunk timings identify the request window as the bottleneck | It is now the answer, and was tested by lifting the limit |
| "Gossipsub was the fastest" and "pushes without EC are the fastest Waggle variant" contradict the run of pushes with EC | Corrected. Pushes with EC is the fastest arm, now on two runs |
| Gossipsub bytes are not "only known from the wire counters": its traffic telemetry gives them per topic | `scripts/analyze.py` now reads them: 2.66 MB per aggregate |
| "No measurable cost in CPU" overclaims | Reworded, with what the timer leaves out |
| "The arms stay comparable" under loss: signers per aggregate, missed duties and aggregates per slot differ | Signers per aggregate are in the tables, and the text says so |
| That aggregates delay the next block is a correlation, not a mechanism | Softened, with the run that contradicts the simple version of it |
| Slots where nobody published were left out of the latency curve (three slots in all) | They count as never held |
| An aggregator node with two aggregators of the committee was counted once | Fixed |
| The peers of the aggregator rebuild at once only because four peers and two pushes per chunk give them exactly 32 chunks | Was a limitation already. Now tested with nine peers |
| Omitted: the ordered stream per topic, the waiting on exactly 32 requests, the send accounting | All three are below |

Two things it found that are not about the experiment:

- **A send can be lost without the engine knowing.** `beacon-chain/p2p/waggle_pq.go:156` returns success
  whatever go-waggle does, and go-waggle drops a message when the queue of the peer is full or its stream is
  missing. The engine then counts the chunk as sent and never serves it to that peer again
  (`beacon-chain/p2p/woof/dissemination.go:92`). The queue holds 1,024 messages per peer and no run here filled it
  (no drop in any log), but many committees per slot would. This is in the base branch, with or without coding.
- **Chunks rebuilt by decoding are announced late.** A node holds the 32 chunks it did not receive only once the
  aggregate has passed validation (`beacon-chain/p2p/woof/woof.go:454`), then announces within 50 ms. That was the
  rule this experiment was given (verify, then serve), and it costs a node behind it about 10 to 60 ms.

## What to change, in the order the data supports

1. **Lift the request limit of the pull path**, or make it a budget in bytes. One request per peer is right for
   repairing after pushes and wrong for pulling a whole proof. Measured here.
2. **Decline an aggregate that is already covered when its header arrives**, before pulling it. Up to half of
   the bytes under loss. Not implemented. It needs a decision on who then serves that aggregate to nodes that do
   need it, as on gossipsub.
3. **Keep the erasure coding**, with a scheduler made for it: spread the requests over the peers that announced,
   prefer peers that answered, ask for a few chunks more than needed (`--woof-ec-request-surplus` exists and was
   not used in any run), and let the aggregator push 32 chunks to each peer whatever their number.
4. **For the push profile, bound the pushes.** 1.6 unneeded chunks for each one kept is why an aggregate costs
   it 4 MB where WAP needs 1.6 MB. A node that holds 32 chunks needs no more, and its peers learn it one
   announcement late.
5. **Loss.** One ordered stream per topic and peer makes every chunk wait for the one before it. Chunks on their
   own streams, or as datagrams, would let the coding absorb a lost packet instead of waiting for it.
6. **Fix the send accounting** of `beacon-chain/p2p/waggle_pq.go:156` before any run with many committees.

## Limitations

- **Laptop scale.** Ten nodes, three hops at most, on one Apple M4 Pro (14 cores, 16 GB Docker VM). pq-devnet-2
  has 182 nodes. More hops favour the transports that do not wait for the whole proof at each hop.
- **Four peers per node** in the main sweep, which was the brief. WOOF uses every topic peer, so its pull rate
  grows with their number and the cost of one request per peer shrinks, while gossipsub stays at its mesh.
  The nine-peer runs are one run per arm, on a network of diameter one.
- **One run for most arms with the limit lifted.** WAP + EC has 3 runs, the other three one run of 30 slots per scenario each. The medians of the runs of an arm agree
  within 8% for the whole proof of an aggregate, and within 13% for the first verified aggregate of a slot, except
  WAP + EC as specified (0.62, 0.81 and 0.71 s), whose median falls on the step between the peers of the aggregator
  and the nodes behind them. With one run, a difference under 10% between two arms means little.
- **One committee per slot**, so one to three aggregates of 163 kB at a time on 50 Mbit/s links. Nothing queues.
  The devnet's proofs are nearer 300 kB and a real network has more committees: there the bytes a transport sends
  turn into delay, which this testbed does not show.
- **Emulated network.** Fixed per-node delays, independent 1% loss, token-bucket rate caps. No congestion from
  other traffic, no correlated loss, no geography. Random loss of 1% is hard on loss-based congestion control at
  these round trips, for every arm.
- **libp2p chose the transport of each connection.** Every link was QUIC in 21 of the 25 runs. One to three
  links were TCP in one run each of B32, B48 and D, and one in the nine-peer run of WAP + EC with the limit lifted.
  The runs made for this version record it in `health-*.txt`.
- **Scenarios are cumulative and always in the same order**, in one network per run. Scenario (iii) includes the
  1% loss of scenario (ii). The first run of B32 was restarted once after a script edit broke it.
- **Withholders spare their own aggregates**, and are placed so that every other node has exactly one among its
  four peers. An adversary would do worse.
- **Votes split in a quarter of the slots even without loss** (1 to 10 of 30 slots per run, 7 at the median, in
  every arm). Two
  vote variants need two aggregates, so the aggregates per slot and the bytes per slot of a single run carry
  that noise. Bytes per aggregate do not.
- **The slot measure leaves out the nodes that published**, and takes the first verified aggregate whatever it
  covers. Counting all ten nodes, a publisher at the time it published, lowers every median and keeps the order:
  without loss 0.53 s on gossipsub against 0.55 s on WAP + EC with the limit lifted, with loss 1.30 s against 1.13 s.
- **Prysm only**, from one host.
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
  (`beacon-chain/p2p/woof/dissemination.go:138`), and holds all 64 once validation does not reject the aggregate
  (`beacon-chain/p2p/woof/woof.go:454`).
- The request limit is `MaxRequestsPerPeer` of `beacon-chain/p2p/woof/woof.go:125`. `--woof-max-requests-per-peer`
  (`cmd/beacon-chain/flags/base.go:390`) overrides it. Nothing else differs between an arm and its `w64` twin.
- The validator client takes the coding flags too (`validator/node/proof_chunks.go:14`): it signs the header,
  which holds the root.
- With the flags off, chunks, roots and messages are those of the base commit, checked against values taken from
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

# The first sweep.
ec-experiment/scripts/run.sh D run1
ec-experiment/scripts/run.sh C run1
ec-experiment/scripts/run.sh A run1
FIRST=1 RUNS=1 ec-experiment/scripts/sweep.sh B32
FIRST=2 RUNS=1 ec-experiment/scripts/sweep.sh A B32 C D
FIRST=3 RUNS=1 ec-experiment/scripts/sweep.sh B32 A D C
FIRST=1 RUNS=1 ec-experiment/scripts/sweep.sh A2 C32 B48

# The request limit lifted.
FIRST=1 RUNS=1 ec-experiment/scripts/sweep.sh B32w64 C32w64 Aw64 Cw64
FIRST=2 RUNS=2 ec-experiment/scripts/sweep.sh B32w64

# Nine peers per node.
OUT=$PWD/../ec-experiment-out/sweep-deg9 OFFSETS="1 2 3 4 5" FIRST=1 RUNS=1 ec-experiment/scripts/sweep.sh D B32 B32w64 C32w64
uv run --with matplotlib python3 ec-experiment/scripts/analyze.py "$PWD/../ec-experiment-out/sweep-deg9" ec-experiment/data/nine-peers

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
| `counters.csv` | run, scenario and node: bytes and messages by kind, chunks, timeouts, coding CPU, wire bytes, gossipsub topic bytes |
| `blocks.csv` | run, slot and node: when the node applied the block of the slot |
| `summary.md` | the tables of this report, as generated |

The same files for the nine-peer runs are in `data/nine-peers/`.

