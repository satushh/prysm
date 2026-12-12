### The network of these runs

20 nodes, every node linked to the others. Small nodes: 5 12 19. Large nodes: 3 10 17. 16 committees per slot, proofs of 54,272 bytes. Rates of the devnet classes times 0.2714. Queue of a direction of a small or large node: 271 packets, without jitter.

### Every arm

| Arm | Runs | Slots | Aggregates per committee | Duties not served per committee | Committees without an aggregate | Signers of the first aggregate | Proofs received then ignored | Proofs never received | MB on the topic per aggregate | Announcements of an aggregate a node sends a peer, requests not counted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1 | 32 | 1.66 | 0.00 | 0.0% | 1.8 | 42% | 0% | 1.80 | 8.1 |
| B32: WAP + EC | 1 | 32 | 1.38 | 0.00 | 0.0% | 1.8 | 29% | 0% | 1.47 | 4.7 |

### Small

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 2,505 / 2,804 / 2,932 | 0.0% | 0.0% | 3,727 | 253 / 156 / 388 | 2,736 | 44.8% | 169 ms | 18.4% | 1,576.5 | 5,844 | 28.7% | 99 ms | 32.5 | 1,016.7 | 0.57 |
| B32: WAP + EC | 1,310 / 1,526 / 1,607 | 0.0% | 0.0% | 2,074 | 141 / 49 / 289 | 2,337 | 38.3% | 213 ms | 14.8% | 871.0 | 4,491 | 22.1% | 49 ms | 22.2 | 234.4 | 0.53 |

### Large

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1,109 / 1,582 / 1,681 | 0.0% | 0.0% | 4,912 | 334 / 109 / 1,209 | 4,132 | 20.3% | 24 ms | 0.0% | 337.2 | 5,056 | 12.4% | 6 ms | 0.0 | 95.7 | 0.28 |
| B32: WAP + EC | 851 / 1,068 / 1,142 | 0.0% | 0.0% | 2,349 | 160 / 40 / 788 | 3,352 | 16.5% | 17 ms | 0.2% | 126.3 | 4,295 | 10.5% | 6 ms | 0.0 | 32.9 | 0.39 |

### Supernode

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 910 / 1,185 / 1,397 | 0.0% | 0.0% | 3,972 | 270 / 98 / 2,527 | 5,966 | 1.5% | n/a ms | n/a% | 0.0 | 5,098 | 1.3% | n/a ms | 0.0 | 27.6 | 0.29 |
| B32: WAP + EC | 546 / 995 / 1,053 | 0.0% | 0.0% | 1,882 | 128 / 36 / 1,842 | 4,883 | 1.2% | n/a ms | n/a% | 0.0 | 4,216 | 1.0% | n/a ms | 0.0 | 10.1 | 0.30 |

### All nodes

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 975 / 2,593 / 2,790 | 0.0% | 0.0% | 4,077 | 277 / 109 / 2,008 | 5,207 | 10.8% | 169 ms | 9.2% | 287.1 | 5,204 | 7.0% | 99 ms | 4.9 | 186.2 | 0.30 |
| B32: WAP + EC | 799 / 1,380 / 1,513 | 0.0% | 0.0% | 1,981 | 135 / 39 / 1,451 | 4,271 | 9.1% | 213 ms | 7.5% | 149.6 | 4,269 | 5.6% | 49 ms | 3.3 | 47.2 | 0.34 |

### The uplink of a small node, second by second

Packets a small node offers its uplink in each second of the slot, per slot, and in brackets the share the queue
drops. Aggregates are due 7.2 s into the slot, blocks at its start. Sent packets and dropped ones are counted as
the kernel counts them, and the samples carry whole seconds, so a second is approximate.

| Arm | 0 s | 1 s | 2 s | 3 s | 4 s | 5 s | 6 s | 7 s | 8 s | 9 s | 10 s | 11 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 509 (0%) | 628 (0%) | 269 (0%) | 117 (0%) | 84 (0%) | 80 (0%) | 93 (0%) | 1,958 (41%) | 2,754 (28%) | 1,599 (0%) | 366 (0%) | 91 (0%) |
| B32: WAP + EC | 514 (0%) | 573 (0%) | 289 (0%) | 128 (0%) | 79 (0%) | 80 (0%) | 93 (0%) | 1,881 (32%) | 2,086 (13%) | 292 (0%) | 79 (0%) | 79 (0%) |

### Chunk by chunk

When a node holds its first, 16th, 32nd ... chunk of the first aggregate of a committee: median, in ms after the
aggregator published. A plain proof needs all 64 chunks, a coded one any 32, and a node stops asking then.

| Arm | Class | Chunk 1 | Chunk 16 | Chunk 32 | Chunk 48 | Chunk 56 | Chunk 64 | Proof rebuilt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | Small | 91 | 406 | 1,280 | 1,742 | 1,970 | 2,507 | 2,507 |
| A: WAP | Large | 73 | 282 | 495 | 604 | 697 | 1,110 | 1,110 |
| A: WAP | Supernode | 63 | 191 | 268 | 383 | 465 | 914 | 914 |
| B32: WAP + EC | Small | 95 | 481 | 1,309 |  |  |  | 1,310 |
| B32: WAP + EC | Large | 73 | 297 | 858 |  |  |  | 859 |
| B32: WAP + EC | Supernode | 64 | 191 | 578 |  |  |  | 578 |

### Run by run

Median time to hold a verified aggregate, ms, by node class.

| Arm | Run | Small | Large | Supernode | All |
|---|---|---:|---:|---:|---:|
| A: WAP | run1 | 2,505 | 1,109 | 910 | 975 |
| B32: WAP + EC | run1 | 1,310 | 851 | 546 | 799 |

