### The network of these runs

20 nodes, every node linked to the others. Small nodes: 5 12 19. Large nodes: 3 10 17. 16 committees per slot, proofs of 54,272 bytes. Rates of the devnet classes times 0.2714. Queue of a direction of a small or large node: 271 packets.

### Every arm

| Arm | Runs | Slots | Aggregates per committee | Duties not served per committee | Committees without an aggregate | Signers of the first aggregate | Proofs received then ignored | Proofs never received | MB on the topic per aggregate | Announcements of an aggregate a node sends a peer, requests not counted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1 | 32 | 1.76 | 0.00 | 0.0% | 1.8 | 45% | 0% | 1.70 | 4.9 |
| A-a2: WAP, announce to 2 per round | 1 | 32 | 1.75 | 0.00 | 0.0% | 1.8 | 44% | 0% | 1.62 | 2.5 |
| A-w64: WAP, 64 requests per peer | 1 | 32 | 1.33 | 0.00 | 0.0% | 1.8 | 26% | 0% | 1.59 | 1.0 |
| B32: WAP + EC | 1 | 32 | 1.60 | 0.00 | 0.0% | 1.8 | 39% | 0% | 1.44 | 2.6 |
| B32-w4: WAP + EC, 4 requests per peer | 1 | 32 | 1.36 | 0.00 | 0.0% | 1.8 | 28% | 0% | 1.39 | 1.3 |

### Small

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 2,747 / 3,324 / 3,425 | 0.0% | 0.0% | 2,070 | 141 / 117 / 543 | 2,380 | 39.0% | 196 ms | 12.9% | 605.8 | 4,677 | 23.0% | 56 ms | 1.2 | 320.6 | 0.54 |
| A-a2: WAP, announce to 2 per round | 2,654 / 3,292 / 3,477 | 0.0% | 0.0% | 1,448 | 98 / 115 / 635 | 2,459 | 40.3% | 211 ms | 17.5% | 240.4 | 4,369 | 21.5% | 41 ms | 0.6 | 243.6 | 0.40 |
| A-w64: WAP, 64 requests per peer | 986 / 1,651 / 1,925 | 0.0% | 0.0% | 394 | 27 / 8 / 467 | 1,732 | 28.4% | 273 ms | 17.1% | 91.3 | 3,850 | 18.9% | 66 ms | 4.5 | 382.0 | 0.48 |
| B32: WAP + EC | 1,602 / 2,029 / 2,227 | 0.0% | 0.0% | 1,085 | 74 / 47 / 429 | 1,933 | 31.7% | 190 ms | 14.5% | 304.1 | 3,868 | 19.0% | 50 ms | 3.3 | 114.6 | 0.51 |
| B32-w4: WAP + EC, 4 requests per peer | 1,131 / 1,564 / 1,682 | 0.0% | 0.0% | 511 | 35 / 13 / 386 | 1,704 | 27.9% | 260 ms | 16.0% | 165.4 | 3,466 | 17.0% | 47 ms | 4.1 | 88.3 | 0.49 |

### Large

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1,716 / 2,406 / 2,453 | 0.0% | 0.0% | 2,734 | 186 / 109 / 1,575 | 3,721 | 18.3% | 25 ms | 0.8% | 23.6 | 4,583 | 11.3% | 5 ms | 0.0 | 31.9 | 0.35 |
| A-a2: WAP, announce to 2 per round | 1,710 / 2,492 / 2,607 | 0.0% | 0.0% | 1,427 | 97 / 108 / 1,634 | 3,540 | 17.4% | 34 ms | 0.9% | 3.8 | 4,375 | 10.8% | 5 ms | 0.0 | 21.6 | 0.36 |
| A-w64: WAP, 64 requests per peer | 555 / 1,079 / 1,255 | 0.0% | 0.0% | 401 | 27 / 6 / 913 | 2,361 | 11.6% | 34 ms | 0.8% | 7.4 | 3,381 | 8.3% | 5 ms | 0.0 | 29.4 | 0.34 |
| B32: WAP + EC | 1,105 / 1,452 / 1,544 | 0.0% | 0.0% | 1,272 | 86 / 43 / 1,153 | 2,842 | 14.0% | 24 ms | 0.2% | 13.7 | 3,758 | 9.2% | 5 ms | 0.0 | 10.9 | 0.41 |
| B32-w4: WAP + EC, 4 requests per peer | 634 / 1,104 / 1,261 | 0.0% | 0.0% | 529 | 36 / 11 / 887 | 2,338 | 11.5% | 25 ms | 0.1% | 13.4 | 3,295 | 8.1% | 5 ms | 0.0 | 6.8 | 0.34 |

### Supernode

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1,451 / 2,144 / 2,307 | 0.0% | 0.0% | 2,718 | 185 / 104 / 2,560 | 4,903 | 1.2% | n/a ms | n/a% | 0.0 | 4,226 | 1.0% | n/a ms | 0.0 | 20.4 | 0.33 |
| A-a2: WAP, announce to 2 per round | 1,522 / 2,044 / 2,358 | 0.0% | 0.0% | 1,281 | 87 / 103 / 2,466 | 4,552 | 1.1% | n/a ms | n/a% | 0.0 | 3,964 | 1.0% | n/a ms | 0.0 | 17.8 | 0.34 |
| A-w64: WAP, 64 requests per peer | 517 / 1,110 / 1,244 | 0.0% | 0.0% | 416 | 28 / 5 / 2,074 | 3,783 | 0.9% | n/a ms | n/a% | 0.0 | 3,108 | 0.8% | n/a ms | 0.0 | 30.8 | 0.29 |
| B32: WAP + EC | 922 / 1,344 / 1,448 | 0.0% | 0.0% | 1,278 | 87 / 42 / 2,115 | 4,087 | 1.0% | n/a ms | n/a% | 0.0 | 3,472 | 0.9% | n/a ms | 0.0 | 6.9 | 0.36 |
| B32-w4: WAP + EC, 4 requests per peer | 571 / 1,084 / 1,277 | 0.0% | 0.0% | 542 | 37 / 10 / 1,826 | 3,579 | 0.9% | n/a ms | n/a% | 0.0 | 2,995 | 0.7% | n/a ms | 0.0 | 7.8 | 0.33 |

### All nodes

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1,582 / 2,924 / 3,309 | 0.0% | 0.0% | 2,623 | 178 / 107 / 2,110 | 4,347 | 9.4% | 196 ms | 6.9% | 94.4 | 4,347 | 5.9% | 56 ms | 0.2 | 67.1 | 0.33 |
| A-a2: WAP, announce to 2 per round | 1,664 / 2,863 / 3,266 | 0.0% | 0.0% | 1,328 | 90 / 106 / 2,066 | 4,086 | 9.4% | 211 ms | 9.2% | 36.6 | 4,086 | 5.5% | 41 ms | 0.1 | 52.2 | 0.34 |
| A-w64: WAP, 64 requests per peer | 560 / 1,274 / 1,625 | 0.0% | 0.0% | 410 | 28 / 6 / 1,659 | 3,262 | 6.6% | 273 ms | 8.9% | 14.8 | 3,261 | 4.6% | 66 ms | 0.7 | 83.3 | 0.33 |
| B32: WAP + EC | 1,024 / 1,774 / 2,012 | 0.0% | 0.0% | 1,248 | 85 / 43 / 1,718 | 3,577 | 7.5% | 190 ms | 7.3% | 47.7 | 3,574 | 4.8% | 50 ms | 0.5 | 23.6 | 0.38 |
| B32-w4: WAP + EC, 4 requests per peer | 611 / 1,316 / 1,540 | 0.0% | 0.0% | 535 | 36 / 11 / 1,469 | 3,111 | 6.5% | 260 ms | 8.1% | 26.8 | 3,111 | 4.3% | 47 ms | 0.6 | 19.8 | 0.34 |

### The uplink of a small node, second by second

Packets a small node offers its uplink in each second of the slot, per slot, and in brackets the share the queue
drops. Aggregates are due 7.2 s into the slot, blocks at its start. Sent packets and dropped ones are counted as
the kernel counts them, and the samples carry whole seconds, so a second is approximate.

| Arm | 0 s | 1 s | 2 s | 3 s | 4 s | 5 s | 6 s | 7 s | 8 s | 9 s | 10 s | 11 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 507 (0%) | 620 (0%) | 224 (0%) | 43 (0%) | 14 (0%) | 14 (0%) | 32 (0%) | 895 (11%) | 2,786 (16%) | 2,382 (3%) | 541 (0%) | 27 (0%) |
| A-a2: WAP, announce to 2 per round | 515 (0%) | 637 (0%) | 244 (0%) | 42 (0%) | 18 (0%) | 15 (0%) | 31 (0%) | 564 (1%) | 2,057 (10%) | 2,053 (1%) | 506 (0%) | 27 (0%) |
| A-w64: WAP, 64 requests per peer | 477 (0%) | 663 (1%) | 202 (0%) | 22 (0%) | 11 (0%) | 10 (0%) | 31 (2%) | 651 (7%) | 1,260 (3%) | 355 (0%) | 27 (0%) | 10 (0%) |
| B32: WAP + EC | 460 (0%) | 624 (0%) | 216 (0%) | 25 (0%) | 13 (0%) | 14 (0%) | 34 (2%) | 926 (12%) | 2,435 (8%) | 818 (0%) | 23 (0%) | 13 (0%) |
| B32-w4: WAP + EC, 4 requests per peer | 466 (0%) | 657 (0%) | 220 (0%) | 20 (0%) | 13 (0%) | 12 (0%) | 32 (0%) | 820 (13%) | 1,470 (4%) | 154 (0%) | 13 (0%) | 11 (0%) |

### Chunk by chunk

When a node holds its first, 16th, 32nd ... chunk of the first aggregate of a committee: median, in ms after the
aggregator published. A plain proof needs all 64 chunks, a coded one any 32, and a node stops asking then.

| Arm | Class | Chunk 1 | Chunk 16 | Chunk 32 | Chunk 48 | Chunk 56 | Chunk 64 | Proof rebuilt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | Small | 195 | 637 | 1,696 | 2,268 | 2,434 | 2,758 | 2,758 |
| A: WAP | Large | 200 | 389 | 859 | 1,202 | 1,368 | 1,716 | 1,716 |
| A: WAP | Supernode | 131 | 288 | 668 | 936 | 1,090 | 1,458 | 1,458 |
| A-a2: WAP, announce to 2 per round | Small | 254 | 716 | 1,595 | 2,137 | 2,343 | 2,675 | 2,675 |
| A-a2: WAP, announce to 2 per round | Large | 203 | 427 | 912 | 1,215 | 1,375 | 1,710 | 1,710 |
| A-a2: WAP, announce to 2 per round | Supernode | 196 | 373 | 761 | 1,025 | 1,178 | 1,525 | 1,525 |
| A-w64: WAP, 64 requests per peer | Small | 249 | 299 | 591 | 738 | 870 | 988 | 988 |
| A-w64: WAP, 64 requests per peer | Large | 210 | 223 | 413 | 470 | 519 | 556 | 556 |
| A-w64: WAP, 64 requests per peer | Supernode | 136 | 159 | 375 | 426 | 478 | 526 | 526 |
| B32: WAP + EC | Small | 220 | 787 | 1,608 |  |  |  | 1,608 |
| B32: WAP + EC | Large | 212 | 442 | 1,106 |  |  |  | 1,107 |
| B32: WAP + EC | Supernode | 148 | 303 | 928 |  |  |  | 929 |
| B32-w4: WAP + EC, 4 requests per peer | Small | 242 | 390 | 1,138 |  |  |  | 1,138 |
| B32-w4: WAP + EC, 4 requests per peer | Large | 218 | 323 | 634 |  |  |  | 634 |
| B32-w4: WAP + EC, 4 requests per peer | Supernode | 147 | 220 | 575 |  |  |  | 576 |

### Announce and pull (WAP): the announce cap (2 peers per round) and the erasure coding

Change against the first row of a table in brackets. Runs per row: 1, 1, 1, 0.

Small.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 2,747 | 3,324 | 0.0% | 2,070 | 2,380 | 605.8 | 320.6 |
| Plain chunks, 2 per round | 2,654 (-3%) | 3,292 (-1%) | 0.0% | 1,448 (-30%) | 2,459 (+3%) | 240.4 (-60%) | 243.6 (-24%) |
| Erasure coding, every peer | 1,602 (-42%) | 2,029 (-39%) | 0.0% | 1,085 (-48%) | 1,933 (-19%) | 304.1 (-50%) | 114.6 (-64%) |
| Erasure coding, 2 per round | not run | | | | | | |

Large.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,716 | 2,406 | 0.0% | 2,734 | 3,721 | 23.6 | 31.9 |
| Plain chunks, 2 per round | 1,710 (-0%) | 2,492 (+4%) | 0.0% | 1,427 (-48%) | 3,540 (-5%) | 3.8 (-84%) | 21.6 (-32%) |
| Erasure coding, every peer | 1,105 (-36%) | 1,452 (-40%) | 0.0% | 1,272 (-53%) | 2,842 (-24%) | 13.7 (-42%) | 10.9 (-66%) |
| Erasure coding, 2 per round | not run | | | | | | |

Supernode.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,451 | 2,144 | 0.0% | 2,718 | 4,903 | 0.0 | 20.4 |
| Plain chunks, 2 per round | 1,522 (+5%) | 2,044 (-5%) | 0.0% | 1,281 (-53%) | 4,552 (-7%) | 0.0 | 17.8 (-13%) |
| Erasure coding, every peer | 922 (-36%) | 1,344 (-37%) | 0.0% | 1,278 (-53%) | 4,087 (-17%) | 0.0 | 6.9 (-66%) |
| Erasure coding, 2 per round | not run | | | | | | |

All nodes.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,582 | 2,924 | 0.0% | 2,623 | 4,347 | 94.4 | 67.1 |
| Plain chunks, 2 per round | 1,664 (+5%) | 2,863 (-2%) | 0.0% | 1,328 (-49%) | 4,086 (-6%) | 36.6 (-61%) | 52.2 (-22%) |
| Erasure coding, every peer | 1,024 (-35%) | 1,774 (-39%) | 0.0% | 1,248 (-52%) | 3,577 (-18%) | 47.7 (-50%) | 23.6 (-65%) |
| Erasure coding, 2 per round | not run | | | | | | |

### Run by run

Median time to hold a verified aggregate, ms, by node class.

| Arm | Run | Small | Large | Supernode | All |
|---|---|---:|---:|---:|---:|
| A: WAP | run1 | 2,747 | 1,716 | 1,451 | 1,582 |
| A-a2: WAP, announce to 2 per round | run1 | 2,654 | 1,710 | 1,522 | 1,664 |
| A-w64: WAP, 64 requests per peer | run1 | 986 | 555 | 517 | 560 |
| B32: WAP + EC | run1 | 1,602 | 1,105 | 922 | 1,024 |
| B32-w4: WAP + EC, 4 requests per peer | run1 | 1,131 | 634 | 571 | 611 |

