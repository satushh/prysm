### The network of these runs

20 nodes, every node linked to the others. Small nodes: 5 12 19. Large nodes: 3 10 17. 16 committees per slot, proofs of 54,272 bytes. Rates of the devnet classes times 0.2714. Queue of a direction of a small or large node: 271 packets.

### Every arm

| Arm | Runs | Slots | Aggregates per committee | Duties not served per committee | Committees without an aggregate | Signers of the first aggregate | Proofs received then ignored | Proofs never received | MB on the topic per aggregate | Announcements of an aggregate a node sends a peer, requests not counted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-a6: WAP, announce to 6 per round | 1 | 32 | 1.74 | 0.02 | 0.0% | 1.9 | 44% | 0% | 1.80 | 5.1 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 1 | 32 | 1.61 | 0.03 | 0.4% | 1.9 | 39% | 0% | 1.84 | 4.5 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 1 | 32 | 1.59 | 0.05 | 1.0% | 1.9 | 39% | 0% | 1.91 | 4.1 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 1 | 32 | 1.47 | 0.01 | 0.0% | 1.9 | 34% | 0% | 1.95 | 3.3 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 1 | 32 | 1.49 | 0.04 | 1.0% | 1.9 | 34% | 0% | 1.86 | 3.7 |

### Small

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-a6: WAP, announce to 6 per round | 3,234 / 4,751 / 6,067 | 5.4% | 0.0% | 2,444 | 166 / 177 / 853 | 3,848 | 63.0% | 414 ms | 37.2% | 1,027.5 | 6,625 | 32.5% | 100 ms | 52.9 | 1,471.9 | 0.67 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 2,773 / 4,274 / 6,246 | 2.9% | 0.5% | 1,960 | 133 / 138 / 879 | 3,758 | 61.5% | 394 ms | 36.3% | 883.6 | 6,826 | 33.5% | 109 ms | 71.4 | 1,849.1 | 0.65 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 2,309 / 3,936 / 4,787 | 2.9% | 1.2% | 1,645 | 112 / 104 / 977 | 3,725 | 61.0% | 417 ms | 35.2% | 735.7 | 7,569 | 37.2% | 142 ms | 121.6 | 2,228.8 | 0.70 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 1,814 / 3,558 / 4,296 | 0.7% | 0.0% | 1,126 | 77 / 29 / 1,413 | 4,040 | 66.2% | 436 ms | 42.9% | 599.2 | 7,543 | 37.1% | 134 ms | 78.6 | 2,228.9 | 0.71 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 1,978 / 3,747 / 4,807 | 2.5% | 1.2% | 1,301 | 88 / 57 / 986 | 3,658 | 59.9% | 452 ms | 36.9% | 627.4 | 7,202 | 35.4% | 132 ms | 85.6 | 1,832.8 | 0.74 |

### Large

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-a6: WAP, announce to 6 per round | 1,054 / 1,937 / 3,069 | 0.2% | 0.0% | 2,973 | 202 / 110 / 1,658 | 4,587 | 22.5% | 20 ms | 0.2% | 26.4 | 5,263 | 12.9% | 5 ms | 0.0 | 28.8 | 0.58 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 960 / 1,795 / 3,193 | 0.4% | 0.4% | 2,432 | 165 / 60 / 1,602 | 4,317 | 21.2% | 19 ms | 0.2% | 39.7 | 4,894 | 12.0% | 5 ms | 0.0 | 45.2 | 0.61 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 839 / 1,755 / 3,008 | 1.0% | 1.0% | 2,167 | 147 / 38 / 1,692 | 4,488 | 22.0% | 24 ms | 0.1% | 34.0 | 4,871 | 12.0% | 5 ms | 0.0 | 59.9 | 0.49 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 565 / 1,749 / 2,822 | 0.0% | 0.0% | 1,564 | 106 / 15 / 1,342 | 3,755 | 18.4% | 15 ms | 0.4% | 22.8 | 4,693 | 11.5% | 5 ms | 1.7 | 137.4 | 0.55 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 666 / 2,004 / 2,974 | 1.3% | 1.0% | 1,836 | 125 / 25 / 1,451 | 3,996 | 19.6% | 21 ms | 0.4% | 29.8 | 4,640 | 11.4% | 5 ms | 0.0 | 62.0 | 0.61 |

### Supernode

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-a6: WAP, announce to 6 per round | 918 / 1,936 / 3,103 | 0.2% | 0.0% | 2,676 | 182 / 105 / 2,605 | 5,943 | 1.5% | n/a ms | n/a% | 0.0 | 5,194 | 1.3% | n/a ms | 0.0 | 16.6 | 0.46 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 810 / 1,838 / 3,278 | 0.4% | 0.4% | 2,224 | 151 / 56 / 2,537 | 5,608 | 1.4% | n/a ms | n/a% | 0.0 | 4,813 | 1.2% | n/a ms | 0.0 | 27.4 | 0.55 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 651 / 1,719 / 3,106 | 1.1% | 1.1% | 2,029 | 138 / 36 / 2,651 | 5,626 | 1.4% | n/a ms | n/a% | 0.0 | 4,697 | 1.2% | n/a ms | 0.0 | 45.8 | 0.43 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 493 / 1,811 / 2,815 | 0.0% | 0.0% | 1,512 | 103 / 15 / 2,528 | 5,530 | 1.4% | n/a ms | n/a% | 0.0 | 4,556 | 1.1% | n/a ms | 0.0 | 151.4 | 0.40 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 555 / 1,934 / 2,960 | 1.3% | 1.0% | 1,746 | 119 / 24 / 2,450 | 5,549 | 1.4% | n/a ms | n/a% | 0.0 | 4,632 | 1.1% | n/a ms | 0.0 | 55.9 | 0.54 |

### All nodes

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-a6: WAP, announce to 6 per round | 1,012 / 3,512 / 4,557 | 0.9% | 0.0% | 2,686 | 183 / 117 / 2,200 | 5,425 | 13.9% | 414 ms | 18.7% | 158.1 | 5,419 | 7.7% | 100 ms | 7.9 | 236.7 | 0.47 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 923 / 3,183 / 4,136 | 0.8% | 0.4% | 2,216 | 151 / 69 / 2,148 | 5,137 | 13.4% | 394 ms | 18.2% | 138.5 | 5,127 | 7.7% | 109 ms | 10.7 | 303.3 | 0.60 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 808 / 2,836 / 3,789 | 1.3% | 1.1% | 1,992 | 135 / 46 / 2,256 | 5,170 | 13.4% | 417 ms | 17.7% | 115.5 | 5,154 | 8.2% | 142 ms | 18.2 | 375.4 | 0.45 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 567 / 2,463 / 3,449 | 0.1% | 0.0% | 1,462 | 99 / 17 / 2,183 | 5,040 | 13.6% | 436 ms | 21.6% | 93.3 | 5,025 | 8.1% | 134 ms | 12.0 | 460.9 | 0.46 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 654 / 2,524 / 3,831 | 1.4% | 1.1% | 1,693 | 115 / 29 / 2,080 | 5,033 | 12.9% | 452 ms | 18.6% | 98.6 | 5,018 | 7.8% | 132 ms | 12.8 | 323.4 | 0.58 |

### The uplink of a small node, second by second

Packets a small node offers its uplink in each second of the slot, per slot, and in brackets the share the queue
drops. Aggregates are due 7.2 s into the slot, blocks at its start. Sent packets and dropped ones are counted as
the kernel counts them, and the samples carry whole seconds, so a second is approximate.

| Arm | 0 s | 1 s | 2 s | 3 s | 4 s | 5 s | 6 s | 7 s | 8 s | 9 s | 10 s | 11 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-a6: WAP, announce to 6 per round | 554 (1%) | 719 (1%) | 560 (1%) | 447 (1%) | 234 (0%) | 181 (0%) | 156 (0%) | 969 (32%) | 2,212 (22%) | 2,246 (7%) | 1,707 (2%) | 616 (1%) |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 561 (1%) | 659 (2%) | 614 (1%) | 437 (1%) | 252 (0%) | 170 (0%) | 136 (0%) | 953 (30%) | 1,988 (19%) | 1,925 (8%) | 1,446 (3%) | 625 (1%) |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 691 (0%) | 709 (1%) | 581 (1%) | 450 (1%) | 253 (0%) | 163 (0%) | 137 (0%) | 864 (31%) | 1,804 (16%) | 1,655 (7%) | 1,325 (3%) | 811 (1%) |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 783 (1%) | 770 (3%) | 618 (2%) | 451 (1%) | 280 (0%) | 185 (0%) | 130 (0%) | 797 (26%) | 1,390 (13%) | 1,300 (8%) | 1,104 (4%) | 794 (2%) |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 601 (1%) | 719 (3%) | 558 (1%) | 456 (3%) | 292 (0%) | 232 (1%) | 187 (0%) | 866 (27%) | 1,622 (13%) | 1,462 (6%) | 1,073 (3%) | 561 (2%) |

### Chunk by chunk

When a node holds its first, 16th, 32nd ... chunk of the first aggregate of a committee: median, in ms after the
aggregator published. A plain proof needs all 64 chunks, a coded one any 32, and a node stops asking then.

| Arm | Class | Chunk 1 | Chunk 16 | Chunk 32 | Chunk 48 | Chunk 56 | Chunk 64 | Proof rebuilt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A-a6: WAP, announce to 6 per round | Small | 100 | 1,358 | 1,937 | 2,426 | 2,726 | 3,307 | 3,307 |
| A-a6: WAP, announce to 6 per round | Large | 111 | 352 | 535 | 660 | 746 | 1,055 | 1,056 |
| A-a6: WAP, announce to 6 per round | Supernode | 88 | 284 | 431 | 561 | 644 | 926 | 926 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | Small | 101 | 990 | 1,415 | 1,828 | 2,113 | 2,812 | 2,812 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | Large | 111 | 330 | 477 | 585 | 665 | 970 | 971 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | Supernode | 91 | 253 | 369 | 458 | 523 | 822 | 823 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | Small | 103 | 928 | 1,281 | 1,568 | 1,794 | 2,369 | 2,369 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | Large | 112 | 313 | 436 | 525 | 587 | 859 | 859 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | Supernode | 88 | 239 | 343 | 419 | 475 | 667 | 668 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | Small | 103 | 1,090 | 1,366 | 1,584 | 1,699 | 1,875 | 1,875 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | Large | 113 | 346 | 429 | 486 | 518 | 573 | 573 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | Supernode | 103 | 276 | 361 | 430 | 461 | 502 | 502 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | Small | 104 | 838 | 1,218 | 1,453 | 1,633 | 2,007 | 2,007 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | Large | 111 | 299 | 396 | 477 | 525 | 668 | 668 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | Supernode | 89 | 229 | 313 | 397 | 446 | 560 | 561 |

### Run by run

Median time to hold a verified aggregate, ms, by node class.

| Arm | Run | Small | Large | Supernode | All |
|---|---|---:|---:|---:|---:|
| A-a6: WAP, announce to 6 per round | run1 | 3,234 | 1,054 | 918 | 1,012 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | run1 | 2,773 | 960 | 810 | 923 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | run1 | 2,309 | 839 | 651 | 808 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | run1 | 1,814 | 565 | 493 | 567 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | run1 | 1,978 | 666 | 555 | 654 |

