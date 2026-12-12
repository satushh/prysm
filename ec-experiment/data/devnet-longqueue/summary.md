### The network of these runs

20 nodes, every node linked to the others. Small nodes: 5 12 19. Large nodes: 3 10 17. 16 committees per slot, proofs of 54,272 bytes. Rates of the devnet classes times 0.2714. Queue of a direction of a small or large node: 2714 packets.

### Every arm

| Arm | Runs | Slots | Aggregates per committee | Duties not served per committee | Committees without an aggregate | Signers of the first aggregate | Proofs received then ignored | Proofs never received | MB on the topic per aggregate | Announcements of an aggregate a node sends a peer, requests not counted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1 | 32 | 1.54 | 0.00 | 0.0% | 1.8 | 37% | 0% | 1.83 | 7.8 |
| B32: WAP + EC | 1 | 32 | 1.30 | 0.00 | 0.0% | 1.8 | 24% | 0% | 1.45 | 4.6 |

### Small

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 3,065 / 3,680 / 3,930 | 0.0% | 0.0% | 3,238 | 220 / 175 / 438 | 3,147 | 51.5% | 726 ms | 31.9% | 382.9 | 6,161 | 30.3% | 232 ms | 0.0 | 1,432.5 | 0.54 |
| B32: WAP + EC | 1,347 / 1,622 / 1,719 | 0.0% | 0.0% | 1,840 | 125 / 46 / 293 | 2,516 | 41.2% | 959 ms | 26.5% | 0.0 | 4,336 | 21.3% | 41 ms | 0.0 | 249.8 | 0.52 |

### Large

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1,093 / 1,468 / 1,550 | 0.0% | 0.0% | 4,396 | 299 / 98 / 1,248 | 4,365 | 21.4% | 101 ms | 3.9% | 0.0 | 5,094 | 12.5% | 6 ms | 0.0 | 37.9 | 0.35 |
| B32: WAP + EC | 821 / 1,082 / 1,133 | 0.0% | 0.0% | 2,133 | 145 / 36 / 748 | 3,240 | 15.9% | 59 ms | 2.2% | 0.0 | 4,080 | 10.0% | 5 ms | 0.0 | 15.2 | 0.37 |

### Supernode

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 849 / 1,215 / 1,376 | 0.0% | 0.0% | 3,594 | 244 / 90 / 2,352 | 5,710 | 1.4% | n/a ms | n/a% | 0.0 | 4,907 | 1.2% | n/a ms | 0.0 | 16.5 | 0.31 |
| B32: WAP + EC | 486 / 988 / 1,063 | 0.0% | 0.0% | 1,746 | 119 / 34 / 1,702 | 4,572 | 1.1% | n/a ms | n/a% | 0.0 | 3,999 | 1.0% | n/a ms | 0.0 | 5.0 | 0.34 |

### All nodes

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 958 / 3,227 / 3,631 | 0.0% | 0.0% | 3,661 | 249 / 104 / 1,899 | 5,123 | 11.9% | 726 ms | 17.9% | 57.4 | 5,123 | 7.3% | 232 ms | 0.0 | 232.1 | 0.34 |
| B32: WAP + EC | 630 / 1,439 / 1,608 | 0.0% | 0.0% | 1,818 | 124 / 36 / 1,348 | 4,063 | 9.4% | 959 ms | 14.4% | 0.0 | 4,062 | 5.4% | 41 ms | 0.0 | 43.2 | 0.35 |

### The uplink of a small node, second by second

Packets a small node offers its uplink in each second of the slot, per slot, and in brackets the share the queue
drops. Aggregates are due 7.2 s into the slot, blocks at its start. Sent packets and dropped ones are counted as
the kernel counts them, and the samples carry whole seconds, so a second is approximate.

| Arm | 0 s | 1 s | 2 s | 3 s | 4 s | 5 s | 6 s | 7 s | 8 s | 9 s | 10 s | 11 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 559 (0%) | 797 (0%) | 311 (0%) | 124 (0%) | 80 (0%) | 77 (0%) | 93 (0%) | 1,334 (0%) | 3,102 (12%) | 3,475 (0%) | 1,710 (0%) | 329 (0%) |
| B32: WAP + EC | 467 (0%) | 705 (0%) | 468 (0%) | 117 (0%) | 78 (0%) | 78 (0%) | 93 (0%) | 1,345 (0%) | 3,004 (0%) | 1,240 (0%) | 92 (0%) | 79 (0%) |

### Chunk by chunk

When a node holds its first, 16th, 32nd ... chunk of the first aggregate of a committee: median, in ms after the
aggregator published. A plain proof needs all 64 chunks, a coded one any 32, and a node stops asking then.

| Arm | Class | Chunk 1 | Chunk 16 | Chunk 32 | Chunk 48 | Chunk 56 | Chunk 64 | Proof rebuilt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | Small | 91 | 414 | 1,019 | 1,828 | 2,594 | 3,066 | 3,066 |
| A: WAP | Large | 73 | 289 | 496 | 664 | 737 | 1,096 | 1,096 |
| A: WAP | Supernode | 63 | 191 | 269 | 382 | 462 | 856 | 856 |
| B32: WAP + EC | Small | 98 | 481 | 1,347 |  |  |  | 1,347 |
| B32: WAP + EC | Large | 74 | 300 | 822 |  |  |  | 822 |
| B32: WAP + EC | Supernode | 64 | 193 | 491 |  |  |  | 492 |

### Run by run

Median time to hold a verified aggregate, ms, by node class.

| Arm | Run | Small | Large | Supernode | All |
|---|---|---:|---:|---:|---:|
| A: WAP | run1 | 3,065 | 1,093 | 849 | 958 |
| B32: WAP + EC | run1 | 1,347 | 821 | 486 | 630 |

