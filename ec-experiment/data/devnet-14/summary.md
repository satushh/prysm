### The network of these runs

14 nodes, every node linked to the others. Small nodes: 5 12. Large nodes: 3 10. 16 committees per slot, proofs of 37,120 bytes. Rates of the devnet classes times 0.1857. Queue of a direction of a small or large node: 186 packets.

### Every arm

| Arm | Runs | Slots | Aggregates per committee | Duties not served per committee | Committees without an aggregate | Signers of the first aggregate | Proofs received then ignored | Proofs never received | MB on the topic per aggregate | Announcements of an aggregate a node sends a peer, requests not counted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 2 | 64 | 1.61 | 0.00 | 0.0% | 1.8 | 41% | 0% | 0.93 | 7.4 |
| A-a1: WAP, announce to 1 per round | 2 | 64 | 1.70 | 0.00 | 0.0% | 1.8 | 44% | 0% | 0.83 | 2.0 |
| A-w64: WAP, 64 requests per peer | 1 | 32 | 1.06 | 0.00 | 0.0% | 1.8 | 6% | 0% | 0.83 | 2.2 |
| B32: WAP + EC | 2 | 64 | 1.33 | 0.01 | 0.3% | 1.8 | 27% | 0% | 0.74 | 4.1 |
| B32-a1: WAP + EC, announce to 1 per round | 2 | 64 | 1.41 | 0.00 | 0.0% | 1.8 | 31% | 0% | 0.68 | 1.4 |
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
| A: WAP | 2,884 / 3,325 / 3,513 | 0.0% | 0.0% | 2,088 | 142 / 136 / 227 | 2,126 | 50.9% | 252 ms | 18.2% | 1,705.7 | 4,674 | 33.6% | 138 ms | 63.2 | 927.9 | 0.62 |
| A-a1: WAP, announce to 1 per round | 2,668 / 3,104 / 3,273 | 0.0% | 0.0% | 1,031 | 70 / 126 / 297 | 2,095 | 50.1% | 303 ms | 17.9% | 482.7 | 4,074 | 29.2% | 131 ms | 30.4 | 593.4 | 0.57 |
| A-w64: WAP, 64 requests per peer | 946 / 1,480 / 1,853 | 0.0% | 0.0% | 640 | 44 / 8 / 33 | 1,524 | 36.5% | 401 ms | 15.6% | 44.0 | 3,653 | 26.2% | 93 ms | 112.6 | 467.6 | 0.59 |
| B32: WAP + EC | 1,489 / 1,778 / 2,065 | 0.3% | 0.3% | 1,218 | 83 / 43 / 160 | 1,918 | 45.9% | 301 ms | 20.0% | 624.8 | 3,877 | 27.8% | 116 ms | 42.8 | 233.4 | 0.58 |
| B32-a1: WAP + EC, announce to 1 per round | 1,391 / 1,616 / 1,873 | 0.0% | 0.0% | 493 | 34 / 39 / 220 | 1,858 | 44.5% | 372 ms | 21.5% | 161.7 | 3,514 | 25.2% | 120 ms | 9.7 | 109.1 | 0.57 |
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
| A: WAP | 1,446 / 1,898 / 2,076 | 0.0% | 0.0% | 3,119 | 212 / 99 / 716 | 3,322 | 23.9% | 47 ms | 0.5% | 233.2 | 4,502 | 16.2% | 9 ms | 11.0 | 93.5 | 0.43 |
| A-a1: WAP, announce to 1 per round | 1,488 / 2,024 / 2,156 | 0.0% | 0.0% | 754 | 51 / 101 / 935 | 3,153 | 22.6% | 77 ms | 1.6% | 38.5 | 4,137 | 14.9% | 8 ms | 1.0 | 38.5 | 0.42 |
| A-w64: WAP, 64 requests per peer | 466 / 852 / 1,015 | 0.0% | 0.0% | 486 | 33 / 3 / 264 | 2,331 | 16.7% | 71 ms | 1.9% | 59.0 | 3,529 | 12.7% | 14 ms | 9.7 | 73.1 | 0.41 |
| B32: WAP + EC | 938 / 1,237 / 1,369 | 0.3% | 0.3% | 1,341 | 91 / 33 / 452 | 2,608 | 18.7% | 58 ms | 0.8% | 119.6 | 3,509 | 12.6% | 7 ms | 1.6 | 33.2 | 0.37 |
| B32-a1: WAP + EC, announce to 1 per round | 1,039 / 1,412 / 1,476 | 0.0% | 0.0% | 453 | 31 / 34 / 545 | 2,675 | 19.2% | 88 ms | 2.6% | 62.9 | 3,582 | 12.9% | 8 ms | 2.3 | 17.6 | 0.40 |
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
| A: WAP | 892 / 1,448 / 1,516 | 0.0% | 0.0% | 2,431 | 165 / 87 / 1,821 | 4,884 | 1.8% | n/a ms | n/a% | 0.0 | 4,128 | 1.5% | n/a ms | 0.0 | 21.0 | 0.24 |
| A-a1: WAP, announce to 1 per round | 1,078 / 1,470 / 1,647 | 0.0% | 0.0% | 639 | 43 / 91 / 1,812 | 4,562 | 1.6% | n/a ms | n/a% | 0.0 | 3,964 | 1.4% | n/a ms | 0.0 | 12.0 | 0.25 |
| A-w64: WAP, 64 requests per peer | 230 / 598 / 873 | 0.0% | 0.0% | 454 | 31 / 3 / 1,299 | 3,821 | 1.4% | n/a ms | n/a% | 0.0 | 3,137 | 1.1% | n/a ms | 0.0 | 8.5 | 0.25 |
| B32: WAP + EC | 432 / 983 / 1,077 | 0.3% | 0.3% | 1,067 | 73 / 29 / 1,291 | 3,972 | 1.4% | n/a ms | n/a% | 0.0 | 3,393 | 1.2% | n/a ms | 0.0 | 5.5 | 0.24 |
| B32-a1: WAP + EC, announce to 1 per round | 594 / 1,135 / 1,257 | 0.0% | 0.0% | 390 | 27 / 31 / 1,287 | 3,899 | 1.4% | n/a ms | n/a% | 0.0 | 3,382 | 1.2% | n/a ms | 0.0 | 2.1 | 0.26 |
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
| A: WAP | 1,003 / 3,014 / 3,282 | 0.0% | 0.0% | 2,481 | 169 / 96 / 1,435 | 4,267 | 11.9% | 252 ms | 9.4% | 277.0 | 4,260 | 8.2% | 138 ms | 10.6 | 160.9 | 0.30 |
| A-a1: WAP, announce to 1 per round | 1,203 / 2,812 / 3,080 | 0.0% | 0.0% | 711 | 48 / 98 / 1,470 | 4,008 | 11.6% | 303 ms | 9.7% | 74.5 | 4,004 | 7.3% | 131 ms | 4.5 | 98.8 | 0.28 |
| A-w64: WAP, 64 requests per peer | 346 / 1,110 / 1,439 | 0.0% | 0.0% | 485 | 33 / 3 / 970 | 3,280 | 8.6% | 401 ms | 8.7% | 14.7 | 3,267 | 6.4% | 93 ms | 17.5 | 83.3 | 0.27 |
| B32: WAP + EC | 722 / 1,568 / 1,734 | 0.3% | 0.3% | 1,128 | 77 / 32 / 1,010 | 3,483 | 10.3% | 301 ms | 10.4% | 106.3 | 3,479 | 6.6% | 116 ms | 6.3 | 42.0 | 0.29 |
| B32-a1: WAP + EC, announce to 1 per round | 736 / 1,480 / 1,603 | 0.0% | 0.0% | 414 | 28 / 33 / 1,029 | 3,433 | 10.1% | 372 ms | 12.1% | 32.1 | 3,430 | 6.3% | 120 ms | 1.7 | 19.6 | 0.29 |
| B32-w64: WAP + EC, 64 requests per peer | 291 / 894 / 1,083 | 0.0% | 0.0% | 406 | 28 / 2 / 783 | 3,069 | 8.6% | 388 ms | 9.5% | 13.9 | 3,057 | 6.0% | 89 ms | 15.2 | 20.1 | 0.27 |

### The uplink of a small node, second by second

Packets a small node offers its uplink in each second of the slot, per slot, and in brackets the share the queue
drops. Aggregates are due 7.2 s into the slot, blocks at its start. Sent packets and dropped ones are counted as
the kernel counts them, and the samples carry whole seconds, so a second is approximate.

| Arm | 0 s | 1 s | 2 s | 3 s | 4 s | 5 s | 6 s | 7 s | 8 s | 9 s | 10 s | 11 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | 389 (0%) | 576 (0%) | 297 (0%) | 125 (0%) | 75 (0%) | 70 (0%) | 82 (2%) | 1,775 (41%) | 2,705 (35%) | 1,758 (2%) | 649 (0%) | 105 (0%) |
| A-a1: WAP, announce to 1 per round | 421 (0%) | 513 (0%) | 276 (0%) | 131 (0%) | 81 (0%) | 65 (0%) | 81 (2%) | 646 (8%) | 1,781 (20%) | 1,885 (4%) | 466 (0%) | 72 (0%) |
| A-w64: WAP, 64 requests per peer | 360 (2%) | 553 (3%) | 319 (1%) | 155 (0%) | 96 (0%) | 74 (0%) | 84 (2%) | 1,058 (1%) | 1,070 (0%) | 150 (0%) | 77 (0%) | 62 (0%) |
| B32: WAP + EC | 379 (0%) | 588 (1%) | 336 (0%) | 201 (0%) | 104 (0%) | 74 (0%) | 80 (3%) | 1,426 (28%) | 1,847 (12%) | 380 (0%) | 68 (0%) | 63 (0%) |
| B32-a1: WAP + EC, announce to 1 per round | 380 (1%) | 597 (2%) | 323 (0%) | 163 (0%) | 94 (0%) | 66 (0%) | 76 (2%) | 674 (6%) | 1,547 (7%) | 284 (0%) | 63 (0%) | 61 (0%) |
| B32-w64: WAP + EC, 64 requests per peer | 410 (5%) | 581 (4%) | 383 (0%) | 184 (0%) | 107 (0%) | 76 (0%) | 83 (1%) | 1,024 (0%) | 706 (0%) | 72 (0%) | 72 (0%) | 65 (0%) |

### Chunk by chunk

When a node holds its first, 16th, 32nd ... chunk of the first aggregate of a committee: median, in ms after the
aggregator published. A plain proof needs all 64 chunks, a coded one any 32, and a node stops asking then.

| Arm | Class | Chunk 1 | Chunk 16 | Chunk 32 | Chunk 48 | Chunk 56 | Chunk 64 | Proof rebuilt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | Small | 99 | 414 | 1,628 | 2,142 | 2,397 | 2,887 | 2,887 |
| A: WAP | Large | 78 | 394 | 676 | 975 | 1,109 | 1,450 | 1,450 |
| A: WAP | Supernode | 43 | 184 | 270 | 382 | 465 | 897 | 897 |
| A-a1: WAP, announce to 1 per round | Small | 97 | 532 | 1,416 | 1,987 | 2,208 | 2,672 | 2,672 |
| A-a1: WAP, announce to 1 per round | Large | 78 | 512 | 833 | 1,095 | 1,206 | 1,490 | 1,491 |
| A-a1: WAP, announce to 1 per round | Supernode | 43 | 297 | 455 | 583 | 665 | 1,084 | 1,084 |
| A-w64: WAP, 64 requests per peer | Small | 106 | 415 | 653 | 801 | 870 | 949 | 949 |
| A-w64: WAP, 64 requests per peer | Large | 80 | 313 | 396 | 416 | 439 | 465 | 465 |
| A-w64: WAP, 64 requests per peer | Supernode | 43 | 167 | 191 | 212 | 222 | 231 | 231 |
| B32: WAP + EC | Small | 112 | 566 | 1,489 |  |  |  | 1,489 |
| B32: WAP + EC | Large | 79 | 395 | 940 |  |  |  | 940 |
| B32: WAP + EC | Supernode | 44 | 186 | 440 |  |  |  | 440 |
| B32-a1: WAP + EC, announce to 1 per round | Small | 107 | 604 | 1,390 |  |  |  | 1,390 |
| B32-a1: WAP + EC, announce to 1 per round | Large | 79 | 527 | 1,042 |  |  |  | 1,042 |
| B32-a1: WAP + EC, announce to 1 per round | Supernode | 43 | 302 | 607 |  |  |  | 607 |
| B32-w64: WAP + EC, 64 requests per peer | Small | 129 | 518 | 807 |  |  |  | 808 |
| B32-w64: WAP + EC, 64 requests per peer | Large | 83 | 315 | 407 |  |  |  | 407 |
| B32-w64: WAP + EC, 64 requests per peer | Supernode | 43 | 180 | 210 |  |  |  | 210 |

### Announce and pull (WAP): the announce cap (1 peers per round) and the erasure coding

Change against the first row of a table in brackets. Runs per row: 2, 2, 2, 2.

Small.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 2,884 | 3,325 | 0.0% | 2,088 | 2,126 | 1,705.7 | 927.9 |
| Plain chunks, 1 per round | 2,668 (-7%) | 3,104 (-7%) | 0.0% | 1,031 (-51%) | 2,095 (-1%) | 482.7 (-72%) | 593.4 (-36%) |
| Erasure coding, every peer | 1,489 (-48%) | 1,778 (-47%) | 0.3% | 1,218 (-42%) | 1,918 (-10%) | 624.8 (-63%) | 233.4 (-75%) |
| Erasure coding, 1 per round | 1,391 (-52%) | 1,616 (-51%) | 0.0% | 493 (-76%) | 1,858 (-13%) | 161.7 (-91%) | 109.1 (-88%) |

Large.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,446 | 1,898 | 0.0% | 3,119 | 3,322 | 233.2 | 93.5 |
| Plain chunks, 1 per round | 1,488 (+3%) | 2,024 (+7%) | 0.0% | 754 (-76%) | 3,153 (-5%) | 38.5 (-83%) | 38.5 (-59%) |
| Erasure coding, every peer | 938 (-35%) | 1,237 (-35%) | 0.3% | 1,341 (-57%) | 2,608 (-22%) | 119.6 (-49%) | 33.2 (-64%) |
| Erasure coding, 1 per round | 1,039 (-28%) | 1,412 (-26%) | 0.0% | 453 (-85%) | 2,675 (-19%) | 62.9 (-73%) | 17.6 (-81%) |

Supernode.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 892 | 1,448 | 0.0% | 2,431 | 4,884 | 0.0 | 21.0 |
| Plain chunks, 1 per round | 1,078 (+21%) | 1,470 (+2%) | 0.0% | 639 (-74%) | 4,562 (-7%) | 0.0 | 12.0 (-43%) |
| Erasure coding, every peer | 432 (-52%) | 983 (-32%) | 0.3% | 1,067 (-56%) | 3,972 (-19%) | 0.0 | 5.5 (-74%) |
| Erasure coding, 1 per round | 594 (-33%) | 1,135 (-22%) | 0.0% | 390 (-84%) | 3,899 (-20%) | 0.0 | 2.1 (-90%) |

All nodes.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,003 | 3,014 | 0.0% | 2,481 | 4,267 | 277.0 | 160.9 |
| Plain chunks, 1 per round | 1,203 (+20%) | 2,812 (-7%) | 0.0% | 711 (-71%) | 4,008 (-6%) | 74.5 (-73%) | 98.8 (-39%) |
| Erasure coding, every peer | 722 (-28%) | 1,568 (-48%) | 0.3% | 1,128 (-55%) | 3,483 (-18%) | 106.3 (-62%) | 42.0 (-74%) |
| Erasure coding, 1 per round | 736 (-27%) | 1,480 (-51%) | 0.0% | 414 (-83%) | 3,433 (-20%) | 32.1 (-88%) | 19.6 (-88%) |

### Run by run

Median time to hold a verified aggregate, ms, by node class.

| Arm | Run | Small | Large | Supernode | All |
|---|---|---:|---:|---:|---:|
| A: WAP | run1 | 2,882 | 1,454 | 893 | 1,007 |
| A: WAP | run2 | 2,886 | 1,442 | 890 | 998 |
| A-a1: WAP, announce to 1 per round | run1 | 2,695 | 1,483 | 1,080 | 1,200 |
| A-a1: WAP, announce to 1 per round | run2 | 2,643 | 1,491 | 1,075 | 1,205 |
| A-w64: WAP, 64 requests per peer | run1 | 946 | 466 | 230 | 346 |
| B32: WAP + EC | run1 | 1,486 | 946 | 428 | 719 |
| B32: WAP + EC | run2 | 1,494 | 934 | 435 | 724 |
| B32-a1: WAP + EC, announce to 1 per round | run1 | 1,391 | 1,028 | 589 | 732 |
| B32-a1: WAP + EC, announce to 1 per round | run2 | 1,389 | 1,048 | 601 | 739 |
| B32-w64: WAP + EC, 64 requests per peer | run1 | 806 | 407 | 210 | 291 |

