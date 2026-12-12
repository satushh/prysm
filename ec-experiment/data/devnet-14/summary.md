### The network of these runs

14 nodes, every node linked to the others. Small nodes: 5 12. Large nodes: 3 10. 16 committees per slot, proofs of 37,120 bytes. Rates of the devnet classes times 0.1857. Queue of a direction of a small or large node: 186 packets.

### Every arm

| Arm | Runs | Slots | Aggregates per committee | Duties not served per committee | Committees without an aggregate | Signers of the first aggregate | Proofs received then ignored | Proofs never received | MB on the topic per aggregate | Times a node tells a peer about an aggregate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1 | 32 | 1.62 | 0.00 | 0.0% | 1.8 | 41% | 0% | 0.93 | 7.5 |
| A-a1: WAP, announce to 1 per round | 1 | 32 | 1.71 | 0.00 | 0.0% | 1.8 | 45% | 0% | 0.83 | 2.0 |
| A-w64: WAP, 64 requests per peer | 1 | 32 | 1.06 | 0.00 | 0.0% | 1.8 | 6% | 0% | 0.83 | 2.2 |
| B32: WAP + EC | 1 | 32 | 1.32 | 0.00 | 0.0% | 1.8 | 26% | 0% | 0.73 | 4.0 |
| B32-a1: WAP + EC, announce to 1 per round | 1 | 32 | 1.40 | 0.00 | 0.0% | 1.8 | 31% | 0% | 0.68 | 1.4 |
| B32-w64: WAP + EC, 64 requests per peer | 1 | 32 | 1.03 | 0.00 | 0.0% | 1.8 | 3% | 0% | 0.69 | 1.9 |

### Small

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 2,882 / 3,247 / 3,460 | 0.0% | 0.0% | 2,124 | 144 / 137 / 234 | 2,046 | 49.0% | 179 ms | 16.4% | 1,704.3 | 4,479 | 32.2% | 92 ms | 63.7 | 934.9 | 0.54 |
| A-a1: WAP, announce to 1 per round | 2,695 / 3,127 / 3,257 | 0.0% | 0.0% | 1,042 | 71 / 128 / 297 | 2,064 | 49.4% | 224 ms | 16.9% | 487.9 | 4,028 | 28.9% | 83 ms | 31.8 | 614.1 | 0.54 |
| A-w64: WAP, 64 requests per peer | 946 / 1,480 / 1,853 | 0.0% | 0.0% | 640 | 44 / 8 / 33 | 1,524 | 36.5% | 401 ms | 15.6% | 44.0 | 3,653 | 26.2% | 93 ms | 112.6 | 467.6 | 0.59 |
| B32: WAP + EC | 1,486 / 1,725 / 1,903 | 0.0% | 0.0% | 1,217 | 83 / 43 / 155 | 1,980 | 47.4% | 292 ms | 20.6% | 607.4 | 3,839 | 27.6% | 92 ms | 35.2 | 228.2 | 0.58 |
| B32-a1: WAP + EC, announce to 1 per round | 1,391 / 1,614 / 1,905 | 0.0% | 0.0% | 490 | 33 / 40 / 218 | 1,839 | 44.0% | 372 ms | 20.9% | 159.2 | 3,509 | 25.2% | 120 ms | 10.0 | 115.6 | 0.61 |
| B32-w64: WAP + EC, 64 requests per peer | 806 / 1,098 / 1,387 | 0.0% | 0.0% | 583 | 40 / 4 / 11 | 1,586 | 38.0% | 388 ms | 17.0% | 48.1 | 3,466 | 24.9% | 89 ms | 99.6 | 120.0 | 0.61 |

### Large

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1,454 / 1,965 / 2,090 | 0.0% | 0.0% | 3,161 | 215 / 101 / 702 | 3,242 | 23.3% | 34 ms | 0.3% | 234.6 | 4,500 | 16.2% | 8 ms | 14.3 | 101.0 | 0.42 |
| A-a1: WAP, announce to 1 per round | 1,483 / 2,019 / 2,146 | 0.0% | 0.0% | 758 | 52 / 102 / 946 | 3,070 | 22.0% | 41 ms | 1.2% | 33.9 | 4,242 | 15.2% | 8 ms | 1.4 | 41.2 | 0.42 |
| A-w64: WAP, 64 requests per peer | 466 / 852 / 1,015 | 0.0% | 0.0% | 486 | 33 / 3 / 264 | 2,331 | 16.7% | 71 ms | 1.9% | 59.0 | 3,529 | 12.7% | 14 ms | 9.7 | 73.1 | 0.41 |
| B32: WAP + EC | 946 / 1,259 / 1,380 | 0.0% | 0.0% | 1,329 | 90 / 33 / 451 | 2,675 | 19.2% | 58 ms | 1.2% | 121.6 | 3,605 | 12.9% | 7 ms | 2.7 | 33.3 | 0.40 |
| B32-a1: WAP + EC, announce to 1 per round | 1,028 / 1,411 / 1,475 | 0.0% | 0.0% | 449 | 31 / 34 / 544 | 2,547 | 18.3% | 80 ms | 2.3% | 52.9 | 3,404 | 12.2% | 7 ms | 2.9 | 16.3 | 0.39 |
| B32-w64: WAP + EC, 64 requests per peer | 407 / 796 / 949 | 0.0% | 0.0% | 384 | 26 / 2 / 127 | 2,173 | 15.6% | 68 ms | 2.0% | 49.1 | 3,305 | 11.9% | 9 ms | 6.5 | 20.3 | 0.41 |

### Supernode

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 893 / 1,440 / 1,518 | 0.0% | 0.0% | 2,470 | 168 / 88 / 1,846 | 4,916 | 1.8% | n/a ms | n/a% | 0.0 | 4,167 | 1.5% | n/a ms | 0.0 | 21.5 | 0.24 |
| A-a1: WAP, announce to 1 per round | 1,080 / 1,453 / 1,643 | 0.0% | 0.0% | 641 | 44 / 92 / 1,824 | 4,595 | 1.6% | n/a ms | n/a% | 0.0 | 3,963 | 1.4% | n/a ms | 0.0 | 11.7 | 0.24 |
| A-w64: WAP, 64 requests per peer | 230 / 598 / 873 | 0.0% | 0.0% | 454 | 31 / 3 / 1,299 | 3,821 | 1.4% | n/a ms | n/a% | 0.0 | 3,137 | 1.1% | n/a ms | 0.0 | 8.5 | 0.25 |
| B32: WAP + EC | 428 / 982 / 1,069 | 0.0% | 0.0% | 1,049 | 71 / 29 / 1,283 | 3,923 | 1.4% | n/a ms | n/a% | 0.0 | 3,360 | 1.2% | n/a ms | 0.0 | 5.4 | 0.25 |
| B32-a1: WAP + EC, announce to 1 per round | 589 / 1,142 / 1,254 | 0.0% | 0.0% | 386 | 26 / 31 / 1,282 | 3,878 | 1.4% | n/a ms | n/a% | 0.0 | 3,368 | 1.2% | n/a ms | 0.0 | 2.2 | 0.26 |
| B32-w64: WAP + EC, 64 requests per peer | 210 / 487 / 581 | 0.0% | 0.0% | 376 | 26 / 2 / 1,069 | 3,544 | 1.3% | n/a ms | n/a% | 0.0 | 2,926 | 1.1% | n/a ms | 0.0 | 0.1 | 0.23 |

### All nodes

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 1,007 / 2,999 / 3,223 | 0.0% | 0.0% | 2,519 | 171 / 97 / 1,452 | 4,267 | 11.6% | 179 ms | 8.4% | 277.0 | 4,259 | 8.0% | 92 ms | 11.1 | 163.4 | 0.29 |
| A-a1: WAP, announce to 1 per round | 1,200 / 2,858 / 3,116 | 0.0% | 0.0% | 715 | 49 / 98 / 1,480 | 4,016 | 11.4% | 224 ms | 9.0% | 74.5 | 4,012 | 7.3% | 83 ms | 4.7 | 102.0 | 0.27 |
| A-w64: WAP, 64 requests per peer | 346 / 1,110 / 1,439 | 0.0% | 0.0% | 485 | 33 / 3 / 970 | 3,280 | 8.6% | 401 ms | 8.7% | 14.7 | 3,267 | 6.4% | 93 ms | 17.5 | 83.3 | 0.27 |
| B32: WAP + EC | 719 / 1,560 / 1,692 | 0.0% | 0.0% | 1,113 | 76 / 32 / 1,003 | 3,467 | 10.5% | 292 ms | 10.9% | 104.1 | 3,463 | 6.6% | 92 ms | 5.4 | 41.2 | 0.32 |
| B32-a1: WAP + EC, announce to 1 per round | 732 / 1,483 / 1,604 | 0.0% | 0.0% | 410 | 28 / 32 / 1,024 | 3,397 | 9.9% | 372 ms | 11.6% | 30.3 | 3,393 | 6.2% | 120 ms | 1.8 | 20.4 | 0.29 |
| B32-w64: WAP + EC, 64 requests per peer | 291 / 894 / 1,083 | 0.0% | 0.0% | 406 | 28 / 2 / 783 | 3,069 | 8.6% | 388 ms | 9.5% | 13.9 | 3,057 | 6.0% | 89 ms | 15.2 | 20.1 | 0.27 |

### The uplink of a small node, second by second

Packets a small node offers its uplink in each second of the slot, per slot, and in brackets the share the queue
drops. Aggregates are due 7.2 s into the slot, blocks at its start. Sent packets and dropped ones are counted as
the kernel counts them, and the samples carry whole seconds, so a second is approximate.

| Arm | 0 s | 1 s | 2 s | 3 s | 4 s | 5 s | 6 s | 7 s | 8 s | 9 s | 10 s | 11 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 449 (0%) | 513 (0%) | 235 (0%) | 91 (0%) | 64 (0%) | 62 (0%) | 76 (1%) | 1,767 (41%) | 2,710 (35%) | 1,744 (2%) | 644 (0%) | 102 (0%) |
| A-a1: WAP, announce to 1 per round | 466 (0%) | 484 (0%) | 260 (0%) | 123 (0%) | 74 (0%) | 65 (0%) | 85 (1%) | 651 (9%) | 1,780 (20%) | 1,884 (4%) | 512 (0%) | 78 (0%) |
| A-w64: WAP, 64 requests per peer | 360 (2%) | 553 (3%) | 319 (1%) | 155 (0%) | 96 (0%) | 74 (0%) | 84 (2%) | 1,058 (1%) | 1,070 (0%) | 150 (0%) | 77 (0%) | 62 (0%) |
| B32: WAP + EC | 372 (0%) | 560 (0%) | 333 (0%) | 212 (0%) | 112 (0%) | 77 (0%) | 82 (2%) | 1,404 (27%) | 1,868 (12%) | 360 (0%) | 65 (0%) | 62 (0%) |
| B32-a1: WAP + EC, announce to 1 per round | 360 (0%) | 602 (2%) | 310 (0%) | 155 (0%) | 97 (0%) | 62 (0%) | 74 (1%) | 684 (6%) | 1,525 (7%) | 276 (0%) | 64 (0%) | 59 (0%) |
| B32-w64: WAP + EC, 64 requests per peer | 410 (5%) | 581 (4%) | 383 (0%) | 184 (0%) | 107 (0%) | 76 (0%) | 83 (1%) | 1,024 (0%) | 706 (0%) | 72 (0%) | 72 (0%) | 65 (0%) |

### Chunk by chunk

When a node holds its first, 16th, 32nd ... chunk of the first aggregate of a committee: median, in ms after the
aggregator published. A plain proof needs all 64 chunks, a coded one any 32, and a node stops asking then.

| Arm | Class | Chunk 1 | Chunk 16 | Chunk 32 | Chunk 48 | Chunk 56 | Chunk 64 | Proof rebuilt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | Small | 96 | 413 | 1,633 | 2,134 | 2,389 | 2,886 | 2,886 |
| A: WAP | Large | 78 | 394 | 676 | 992 | 1,119 | 1,459 | 1,459 |
| A: WAP | Supernode | 43 | 185 | 268 | 379 | 463 | 899 | 899 |
| A-a1: WAP, announce to 1 per round | Small | 99 | 541 | 1,423 | 2,005 | 2,223 | 2,700 | 2,700 |
| A-a1: WAP, announce to 1 per round | Large | 77 | 512 | 825 | 1,104 | 1,214 | 1,488 | 1,488 |
| A-a1: WAP, announce to 1 per round | Supernode | 43 | 299 | 459 | 586 | 669 | 1,086 | 1,086 |
| A-w64: WAP, 64 requests per peer | Small | 106 | 415 | 653 | 801 | 870 | 949 | 949 |
| A-w64: WAP, 64 requests per peer | Large | 80 | 313 | 396 | 416 | 439 | 465 | 465 |
| A-w64: WAP, 64 requests per peer | Supernode | 43 | 167 | 191 | 212 | 222 | 231 | 231 |
| B32: WAP + EC | Small | 113 | 559 | 1,486 |  |  |  | 1,486 |
| B32: WAP + EC | Large | 80 | 396 | 948 |  |  |  | 948 |
| B32: WAP + EC | Supernode | 43 | 187 | 436 |  |  |  | 437 |
| B32-a1: WAP + EC, announce to 1 per round | Small | 109 | 605 | 1,391 |  |  |  | 1,391 |
| B32-a1: WAP + EC, announce to 1 per round | Large | 79 | 533 | 1,036 |  |  |  | 1,036 |
| B32-a1: WAP + EC, announce to 1 per round | Supernode | 43 | 294 | 598 |  |  |  | 598 |
| B32-w64: WAP + EC, 64 requests per peer | Small | 129 | 518 | 807 |  |  |  | 808 |
| B32-w64: WAP + EC, 64 requests per peer | Large | 83 | 315 | 407 |  |  |  | 407 |
| B32-w64: WAP + EC, 64 requests per peer | Supernode | 43 | 180 | 210 |  |  |  | 210 |

### Announce and pull (WAP): the announce cap (1 peers per round) and the erasure coding

Change against the first row of a table in brackets. Runs per row: 1, 1, 1, 1.

Small.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 2,882 | 3,247 | 0.0% | 2,124 | 2,046 | 1,704.3 | 934.9 |
| Plain chunks, 1 per round | 2,695 (-6%) | 3,127 (-4%) | 0.0% | 1,042 (-51%) | 2,064 (+1%) | 487.9 (-71%) | 614.1 (-34%) |
| Erasure coding, every peer | 1,486 (-48%) | 1,725 (-47%) | 0.0% | 1,217 (-43%) | 1,980 (-3%) | 607.4 (-64%) | 228.2 (-76%) |
| Erasure coding, 1 per round | 1,391 (-52%) | 1,614 (-50%) | 0.0% | 490 (-77%) | 1,839 (-10%) | 159.2 (-91%) | 115.6 (-88%) |

Large.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,454 | 1,965 | 0.0% | 3,161 | 3,242 | 234.6 | 101.0 |
| Plain chunks, 1 per round | 1,483 (+2%) | 2,019 (+3%) | 0.0% | 758 (-76%) | 3,070 (-5%) | 33.9 (-86%) | 41.2 (-59%) |
| Erasure coding, every peer | 946 (-35%) | 1,259 (-36%) | 0.0% | 1,329 (-58%) | 2,675 (-17%) | 121.6 (-48%) | 33.3 (-67%) |
| Erasure coding, 1 per round | 1,028 (-29%) | 1,411 (-28%) | 0.0% | 449 (-86%) | 2,547 (-21%) | 52.9 (-77%) | 16.3 (-84%) |

Supernode.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 893 | 1,440 | 0.0% | 2,470 | 4,916 | 0.0 | 21.5 |
| Plain chunks, 1 per round | 1,080 (+21%) | 1,453 (+1%) | 0.0% | 641 (-74%) | 4,595 (-7%) | 0.0 | 11.7 (-46%) |
| Erasure coding, every peer | 428 (-52%) | 982 (-32%) | 0.0% | 1,049 (-58%) | 3,923 (-20%) | 0.0 | 5.4 (-75%) |
| Erasure coding, 1 per round | 589 (-34%) | 1,142 (-21%) | 0.0% | 386 (-84%) | 3,878 (-21%) | 0.0 | 2.2 (-90%) |

All nodes.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,007 | 2,999 | 0.0% | 2,519 | 4,267 | 277.0 | 163.4 |
| Plain chunks, 1 per round | 1,200 (+19%) | 2,858 (-5%) | 0.0% | 715 (-72%) | 4,016 (-6%) | 74.5 (-73%) | 102.0 (-38%) |
| Erasure coding, every peer | 719 (-29%) | 1,560 (-48%) | 0.0% | 1,113 (-56%) | 3,467 (-19%) | 104.1 (-62%) | 41.2 (-75%) |
| Erasure coding, 1 per round | 732 (-27%) | 1,483 (-51%) | 0.0% | 410 (-84%) | 3,397 (-20%) | 30.3 (-89%) | 20.4 (-88%) |

### Run by run

Median time to hold a verified aggregate, ms, by node class.

| Arm | Run | Small | Large | Supernode | All |
|---|---|---:|---:|---:|---:|
| A: WAP | run1 | 2,882 | 1,454 | 893 | 1,007 |
| A-a1: WAP, announce to 1 per round | run1 | 2,695 | 1,483 | 1,080 | 1,200 |
| A-w64: WAP, 64 requests per peer | run1 | 946 | 466 | 230 | 346 |
| B32: WAP + EC | run1 | 1,486 | 946 | 428 | 719 |
| B32-a1: WAP + EC, announce to 1 per round | run1 | 1,391 | 1,028 | 589 | 732 |
| B32-w64: WAP + EC, 64 requests per peer | run1 | 806 | 407 | 210 | 291 |

