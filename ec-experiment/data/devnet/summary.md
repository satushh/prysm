### The network of these runs

20 nodes, every node linked to the others. Small nodes: 5 12 19. Large nodes: 3 10 17. 16 committees per slot, proofs of 54,272 bytes. Rates of the devnet classes times 0.2714. Queue of a direction of a small or large node: 271 packets.

### Every arm

| Arm | Runs | Slots | Aggregates per committee | Duties not served per committee | Committees without an aggregate | Signers of the first aggregate | Proofs received then ignored | Proofs never received | MB on the topic per aggregate | Announcements of an aggregate a node sends a peer, requests not counted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D: Gossipsub | 3 | 96 | 1.02 | 0.00 | 0.0% | 1.8 | 2% | 0% | 7.74 | n/a |
| D-p: Gossipsub, every aggregator publishes | 1 | 32 | 1.83 | 0.00 | 0.0% | 1.8 | 42% | 3% | 4.86 | n/a |
| A: WAP | 3 | 96 | 1.68 | 0.00 | 0.0% | 1.8 | 43% | 0% | 1.84 | 8.2 |
| A-a2: WAP, announce to 2 per round | 3 | 96 | 1.66 | 0.00 | 0.1% | 1.8 | 42% | 0% | 1.61 | 2.4 |
| A-a6: WAP, announce to 6 per round | 3 | 96 | 1.67 | 0.00 | 0.0% | 1.8 | 42% | 0% | 1.72 | 4.6 |
| A-p: WAP, every aggregator publishes | 1 | 32 | 1.83 | 0.00 | 0.0% | 1.8 | 47% | 0% | 1.84 | 8.2 |
| A-w2: WAP, 2 requests per peer | 1 | 32 | 1.59 | 0.00 | 0.0% | 1.8 | 39% | 0% | 1.83 | 6.3 |
| A-w4: WAP, 4 requests per peer | 1 | 32 | 1.52 | 0.00 | 0.0% | 1.8 | 36% | 0% | 1.77 | 5.0 |
| A-w64: WAP, 64 requests per peer | 2 | 64 | 1.14 | 0.00 | 0.0% | 1.8 | 13% | 0% | 1.58 | 2.6 |
| A-w8: WAP, 8 requests per peer | 1 | 32 | 1.37 | 0.00 | 0.0% | 1.8 | 28% | 0% | 1.65 | 4.2 |
| A-a2-w64: WAP, announce to 2 per round, 64 requests per peer | 1 | 32 | 1.37 | 0.00 | 0.0% | 1.8 | 28% | 0% | 1.51 | 1.5 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 1 | 32 | 1.59 | 0.00 | 0.0% | 1.8 | 39% | 0% | 1.73 | 4.0 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 1 | 32 | 1.46 | 0.00 | 0.0% | 1.8 | 33% | 0% | 1.68 | 3.4 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 1 | 32 | 1.20 | 0.00 | 0.0% | 1.8 | 17% | 0% | 1.54 | 2.3 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 1 | 32 | 1.39 | 0.00 | 0.0% | 1.8 | 30% | 0% | 1.59 | 2.9 |
| A-w64-p: WAP, 64 requests per peer, every aggregator publishes | 1 | 32 | 1.83 | 0.00 | 0.0% | 1.8 | 46% | 0% | 1.61 | 2.6 |
| B32: WAP + EC | 3 | 96 | 1.41 | 0.00 | 0.0% | 1.8 | 31% | 0% | 1.50 | 4.8 |
| B32-a2: WAP + EC, announce to 2 per round | 3 | 96 | 1.40 | 0.00 | 0.0% | 1.8 | 30% | 0% | 1.36 | 1.7 |
| B32-a6: WAP + EC, announce to 6 per round | 3 | 96 | 1.36 | 0.00 | 0.1% | 1.8 | 28% | 0% | 1.42 | 3.1 |
| B32-p: WAP + EC, every aggregator publishes | 1 | 32 | 1.83 | 0.00 | 0.0% | 1.8 | 47% | 0% | 1.52 | 4.8 |
| B32-s2: WAP + EC, 2 spare requests | 2 | 64 | 1.18 | 0.00 | 0.0% | 1.8 | 16% | 0% | 1.54 | 4.2 |
| B32-w4: WAP + EC, 4 requests per peer | 2 | 64 | 1.04 | 0.00 | 0.1% | 1.8 | 4% | 0% | 1.38 | 2.8 |
| B32-w64: WAP + EC, 64 requests per peer | 2 | 64 | 1.09 | 0.00 | 0.0% | 1.8 | 8% | 0% | 1.36 | 2.2 |
| B32-a2-s2: WAP + EC, announce to 2 per round, 2 spare requests | 1 | 32 | 1.23 | 0.00 | 0.0% | 1.8 | 20% | 0% | 1.43 | 1.5 |
| B32-a2-w64: WAP + EC, announce to 2 per round, 64 requests per peer | 1 | 32 | 1.14 | 0.00 | 0.0% | 1.8 | 13% | 0% | 1.31 | 1.3 |
| B32-a6-w4: WAP + EC, announce to 6 per round, 4 requests per peer | 1 | 32 | 1.14 | 0.00 | 0.0% | 1.8 | 13% | 0% | 1.35 | 2.2 |
| B32-w4-p: WAP + EC, 4 requests per peer, every aggregator publishes | 1 | 32 | 1.83 | 0.00 | 0.0% | 1.8 | 46% | 0% | 1.39 | 2.8 |
| C: Pushes | 1 | 32 | 1.27 | 0.00 | 0.0% | 1.8 | 22% | 0% | 3.92 | 8.1 |
| C-a2: Pushes, announce to 2 per round | 1 | 32 | 1.46 | 0.00 | 0.0% | 1.8 | 33% | 0% | 3.40 | 2.4 |
| C32: Pushes + EC | 1 | 32 | 1.03 | 0.01 | 0.2% | 1.8 | 3% | 0% | 3.60 | 4.3 |
| C32-a2: Pushes + EC, announce to 2 per round | 1 | 32 | 1.03 | 0.00 | 0.0% | 1.8 | 3% | 0% | 3.33 | 1.4 |

### Small

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D: Gossipsub | 1,214 / 4,815 / 6,098 | 6.7% | 0.0% | n/a | n/a / n/a / n/a | 5,286 | 86.6% | 574 ms | 65.8% | 118.2 | 14,620 | 71.8% | 371 ms | 80.6 | n/a | 1.42 |
| D-p: Gossipsub, every aggregator publishes | 1,154 / 4,452 / 5,593 | 4.3% | 0.0% | n/a | n/a / n/a / n/a | 5,244 | 85.9% | 581 ms | 62.8% | 111.2 | 14,341 | 70.5% | 346 ms | 80.8 | n/a | 1.03 |
| A: WAP | 2,853 / 3,187 / 3,329 | 0.0% | 0.0% | 3,653 | 248 / 174 / 381 | 2,934 | 48.0% | 213 ms | 15.8% | 2,409.2 | 6,235 | 30.6% | 96 ms | 54.6 | 1,295.6 | 0.62 |
| A-a2: WAP, announce to 2 per round | 2,417 / 2,767 / 2,926 | 0.1% | 0.1% | 1,788 | 122 / 143 / 423 | 2,577 | 42.2% | 251 ms | 12.6% | 642.8 | 5,228 | 25.7% | 77 ms | 54.3 | 752.2 | 0.58 |
| A-a6: WAP, announce to 6 per round | 2,690 / 3,045 / 3,207 | 0.0% | 0.0% | 2,930 | 199 / 164 / 402 | 2,766 | 45.3% | 211 ms | 14.7% | 1,515.2 | 5,808 | 28.5% | 88 ms | 59.8 | 1,141.7 | 0.64 |
| A-p: WAP, every aggregator publishes | 2,998 / 3,325 / 3,513 | 0.0% | 0.0% | 3,910 | 266 / 196 / 400 | 2,895 | 47.4% | 186 ms | 13.3% | 2,590.6 | 6,724 | 33.0% | 99 ms | 85.1 | 1,528.6 | 0.69 |
| A-w2: WAP, 2 requests per peer | 2,253 / 2,796 / 2,988 | 0.0% | 0.0% | 2,729 | 186 / 125 / 403 | 2,738 | 44.8% | 170 ms | 16.0% | 1,746.9 | 6,400 | 31.4% | 102 ms | 81.7 | 1,483.5 | 0.58 |
| A-w4: WAP, 4 requests per peer | 1,733 / 2,430 / 2,638 | 0.0% | 0.0% | 2,232 | 152 / 71 / 334 | 2,533 | 41.5% | 172 ms | 13.4% | 1,158.7 | 6,152 | 30.2% | 103 ms | 94.1 | 1,193.1 | 0.60 |
| A-w64: WAP, 64 requests per peer | 808 / 1,287 / 1,758 | 0.0% | 0.0% | 1,183 | 80 / 7 / 72 | 1,896 | 31.0% | 400 ms | 11.7% | 33.4 | 4,293 | 21.1% | 62 ms | 58.3 | 348.5 | 0.57 |
| A-w8: WAP, 8 requests per peer | 1,221 / 1,758 / 2,022 | 0.0% | 0.0% | 1,842 | 125 / 34 / 244 | 2,256 | 37.0% | 294 ms | 11.9% | 612.4 | 5,063 | 24.9% | 71 ms | 133.1 | 552.3 | 0.62 |
| A-a2-w64: WAP, announce to 2 per round, 64 requests per peer | 937 / 1,395 / 1,569 | 0.0% | 0.0% | 715 | 49 / 11 / 340 | 2,277 | 37.3% | 289 ms | 14.5% | 152.8 | 4,325 | 21.2% | 72 ms | 9.2 | 257.3 | 0.55 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 2,135 / 2,629 / 2,762 | 0.0% | 0.0% | 2,317 | 158 / 115 / 414 | 2,438 | 39.9% | 198 ms | 13.0% | 1,097.9 | 5,914 | 29.1% | 100 ms | 79.9 | 1,285.1 | 0.63 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 1,588 / 2,163 / 2,382 | 0.0% | 0.0% | 1,764 | 120 / 55 / 358 | 2,388 | 39.1% | 185 ms | 14.5% | 747.0 | 5,262 | 25.9% | 69 ms | 58.2 | 891.4 | 0.56 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 831 / 1,239 / 1,631 | 0.0% | 0.0% | 1,034 | 70 / 8 / 200 | 2,160 | 35.4% | 335 ms | 14.5% | 101.2 | 4,248 | 20.9% | 49 ms | 28.1 | 272.2 | 0.57 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 1,219 / 1,697 / 1,915 | 0.0% | 0.0% | 1,467 | 100 / 28 / 306 | 2,283 | 37.4% | 221 ms | 13.9% | 452.9 | 4,812 | 23.6% | 76 ms | 38.4 | 483.2 | 0.60 |
| A-w64-p: WAP, 64 requests per peer, every aggregator publishes | 887 / 1,614 / 1,769 | 0.0% | 0.0% | 2,034 | 138 / 15 / 73 | 2,167 | 35.5% | 371 ms | 11.8% | 25.5 | 6,092 | 29.9% | 95 ms | 159.2 | 887.5 | 0.62 |
| B32: WAP + EC | 1,452 / 1,718 / 1,912 | 0.0% | 0.0% | 2,077 | 141 / 55 / 287 | 2,416 | 39.6% | 235 ms | 13.1% | 1,180.0 | 4,808 | 23.6% | 55 ms | 34.5 | 348.0 | 0.58 |
| B32-a2: WAP + EC, announce to 2 per round | 1,292 / 1,508 / 1,699 | 0.0% | 0.0% | 925 | 63 / 46 / 332 | 2,375 | 38.9% | 284 ms | 13.8% | 330.9 | 4,090 | 20.1% | 47 ms | 4.0 | 156.2 | 0.52 |
| B32-a6: WAP + EC, announce to 6 per round | 1,341 / 1,605 / 1,734 | 0.1% | 0.1% | 1,635 | 111 / 49 / 286 | 2,506 | 41.0% | 274 ms | 17.0% | 760.9 | 4,459 | 21.9% | 53 ms | 7.6 | 234.0 | 0.53 |
| B32-p: WAP + EC, every aggregator publishes | 1,612 / 1,927 / 2,130 | 0.0% | 0.0% | 2,661 | 181 / 81 / 301 | 2,508 | 41.1% | 149 ms | 10.9% | 1,611.1 | 5,935 | 29.2% | 81 ms | 64.9 | 654.2 | 0.63 |
| B32-s2: WAP + EC, 2 spare requests | 1,276 / 1,531 / 1,721 | 0.0% | 0.0% | 1,553 | 106 / 47 / 308 | 2,317 | 37.9% | 200 ms | 12.4% | 961.6 | 4,283 | 21.0% | 41 ms | 21.1 | 247.9 | 0.55 |
| B32-w4: WAP + EC, 4 requests per peer | 785 / 1,054 / 1,182 | 0.1% | 0.1% | 1,111 | 76 / 11 / 87 | 1,925 | 31.5% | 413 ms | 10.9% | 88.2 | 3,846 | 18.9% | 53 ms | 127.1 | 84.5 | 0.60 |
| B32-w64: WAP + EC, 64 requests per peer | 720 / 1,054 / 1,355 | 0.0% | 0.0% | 970 | 66 / 5 / 29 | 1,859 | 30.4% | 428 ms | 12.4% | 37.2 | 3,891 | 19.1% | 58 ms | 65.3 | 97.4 | 0.56 |
| B32-a2-s2: WAP + EC, announce to 2 per round, 2 spare requests | 1,252 / 1,432 / 1,526 | 0.0% | 0.0% | 756 | 51 / 45 / 332 | 2,353 | 38.5% | 206 ms | 13.8% | 329.3 | 4,011 | 19.7% | 41 ms | 2.8 | 160.5 | 0.54 |
| B32-a2-w64: WAP + EC, announce to 2 per round, 64 requests per peer | 709 / 1,168 / 1,472 | 0.0% | 0.0% | 485 | 33 / 5 / 263 | 2,120 | 34.7% | 320 ms | 16.5% | 125.0 | 3,846 | 18.9% | 62 ms | 10.0 | 59.9 | 0.51 |
| B32-a6-w4: WAP + EC, announce to 6 per round, 4 requests per peer | 838 / 1,168 / 1,486 | 0.0% | 0.0% | 939 | 64 / 11 / 216 | 2,016 | 33.0% | 313 ms | 12.1% | 198.6 | 3,868 | 19.0% | 43 ms | 42.7 | 80.4 | 0.65 |
| B32-w4-p: WAP + EC, 4 requests per peer, every aggregator publishes | 825 / 1,368 / 1,512 | 0.0% | 0.0% | 1,946 | 132 / 20 / 102 | 2,086 | 34.2% | 366 ms | 9.3% | 106.8 | 5,275 | 25.9% | 88 ms | 218.4 | 183.9 | 0.58 |
| C: Pushes | 3,900 / 4,513 / 4,753 | 2.6% | 0.0% | 5,893 | 401 / 93 / 1,407 | 3,833 | 62.8% | 334 ms | 47.0% | 807.8 | 7,827 | 38.5% | 127 ms | 33.5 | 807.5 | 0.60 |
| C-a2: Pushes, announce to 2 per round | 4,048 / 4,683 / 5,051 | 6.1% | 0.0% | 2,244 | 153 / 107 / 1,592 | 3,625 | 59.4% | 360 ms | 42.3% | 610.7 | 7,387 | 36.3% | 124 ms | 25.9 | 1,023.4 | 0.58 |
| C32: Pushes + EC | 1,439 / 2,142 / 2,430 | 0.2% | 0.2% | 2,973 | 202 / 14 / 1,355 | 3,158 | 51.7% | 346 ms | 34.0% | 591.8 | 5,676 | 27.9% | 78 ms | 25.4 | 85.8 | 0.60 |
| C32-a2: Pushes + EC, announce to 2 per round | 1,428 / 2,021 / 2,316 | 0.0% | 0.0% | 874 | 59 / 7 / 1,376 | 3,161 | 51.8% | 368 ms | 35.9% | 552.2 | 5,429 | 26.7% | 78 ms | 21.8 | 32.1 | 0.59 |

### Large

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D: Gossipsub | 505 / 1,676 / 2,086 | 0.0% | 0.0% | n/a | n/a / n/a / n/a | 6,474 | 31.8% | 140 ms | 6.3% | 22.4 | 12,256 | 30.1% | 153 ms | 39.2 | n/a | 0.37 |
| D-p: Gossipsub, every aggregator publishes | 449 / 1,807 / 2,131 | 0.0% | 0.0% | n/a | n/a / n/a / n/a | 6,365 | 31.3% | 148 ms | 6.0% | 20.9 | 12,775 | 31.4% | 157 ms | 46.8 | n/a | 0.38 |
| A: WAP | 1,212 / 1,752 / 1,895 | 0.0% | 0.0% | 5,107 | 347 / 113 / 1,216 | 4,275 | 21.0% | 26 ms | 0.0% | 485.7 | 5,311 | 13.0% | 6 ms | 0.2 | 130.4 | 0.41 |
| A-a2: WAP, announce to 2 per round | 1,172 / 1,537 / 1,658 | 0.1% | 0.1% | 1,181 | 80 / 105 / 1,461 | 4,049 | 19.9% | 37 ms | 0.6% | 13.0 | 4,640 | 11.4% | 5 ms | 0.0 | 32.2 | 0.34 |
| A-a6: WAP, announce to 6 per round | 1,107 / 1,509 / 1,607 | 0.0% | 0.0% | 2,696 | 183 / 108 / 1,340 | 4,200 | 20.6% | 28 ms | 0.1% | 119.8 | 4,933 | 12.1% | 5 ms | 0.0 | 67.6 | 0.36 |
| A-p: WAP, every aggregator publishes | 1,258 / 1,786 / 1,926 | 0.0% | 0.0% | 5,579 | 379 / 124 / 1,264 | 4,540 | 22.3% | 32 ms | 0.0% | 628.1 | 5,683 | 14.0% | 7 ms | 0.7 | 152.9 | 0.43 |
| A-w2: WAP, 2 requests per peer | 1,016 / 1,405 / 1,547 | 0.0% | 0.0% | 3,590 | 244 / 59 / 1,243 | 4,293 | 21.1% | 34 ms | 0.0% | 378.4 | 5,084 | 12.5% | 6 ms | 0.0 | 115.5 | 0.40 |
| A-w4: WAP, 4 requests per peer | 905 / 1,301 / 1,444 | 0.0% | 0.0% | 2,602 | 177 / 35 / 1,130 | 3,722 | 18.3% | 33 ms | 0.0% | 246.8 | 4,729 | 11.6% | 6 ms | 0.0 | 85.7 | 0.40 |
| A-w64: WAP, 64 requests per peer | 385 / 808 / 1,026 | 0.0% | 0.0% | 885 | 60 / 4 / 326 | 2,588 | 12.7% | 34 ms | 0.7% | 30.6 | 3,873 | 9.5% | 5 ms | 1.6 | 53.2 | 0.35 |
| A-w8: WAP, 8 requests per peer | 728 / 1,032 / 1,204 | 0.0% | 0.0% | 1,857 | 126 / 23 / 782 | 3,075 | 15.1% | 10 ms | 0.0% | 115.8 | 4,178 | 10.3% | 5 ms | 3.0 | 39.5 | 0.40 |
| A-a2-w64: WAP, announce to 2 per round, 64 requests per peer | 648 / 1,097 / 1,196 | 0.0% | 0.0% | 644 | 44 / 10 / 949 | 2,888 | 14.2% | 19 ms | 0.1% | 12.0 | 3,931 | 9.7% | 5 ms | 0.0 | 38.2 | 0.36 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 1,012 / 1,352 / 1,495 | 0.0% | 0.0% | 2,174 | 148 / 58 / 1,323 | 3,887 | 19.1% | 31 ms | 0.0% | 144.3 | 4,657 | 11.4% | 5 ms | 0.0 | 85.3 | 0.32 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 908 / 1,225 / 1,414 | 0.0% | 0.0% | 1,668 | 113 / 31 / 1,121 | 3,699 | 18.2% | 41 ms | 0.2% | 129.7 | 4,543 | 11.2% | 5 ms | 0.0 | 76.1 | 0.42 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 474 / 940 / 1,098 | 0.0% | 0.0% | 832 | 57 / 6 / 665 | 2,821 | 13.9% | 33 ms | 0.8% | 31.5 | 3,881 | 9.5% | 5 ms | 0.2 | 50.6 | 0.42 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 773 / 1,081 / 1,201 | 0.0% | 0.0% | 1,340 | 91 / 19 / 956 | 3,165 | 15.6% | 19 ms | 0.0% | 67.7 | 4,195 | 10.3% | 5 ms | 0.0 | 46.3 | 0.40 |
| A-w64-p: WAP, 64 requests per peer, every aggregator publishes | 377 / 774 / 986 | 0.0% | 0.0% | 1,378 | 94 / 7 / 567 | 2,851 | 14.0% | 12 ms | 0.4% | 25.6 | 4,784 | 11.8% | 6 ms | 2.2 | 55.1 | 0.37 |
| B32: WAP + EC | 880 / 1,133 / 1,299 | 0.0% | 0.0% | 2,488 | 169 / 41 / 815 | 3,441 | 16.9% | 37 ms | 0.1% | 181.8 | 4,379 | 10.8% | 6 ms | 0.0 | 38.6 | 0.35 |
| B32-a2: WAP + EC, announce to 2 per round | 898 / 1,221 / 1,318 | 0.0% | 0.0% | 766 | 52 / 39 / 924 | 3,247 | 16.0% | 44 ms | 1.2% | 18.2 | 4,028 | 9.9% | 5 ms | 0.0 | 12.9 | 0.42 |
| B32-a6: WAP + EC, announce to 6 per round | 884 / 1,144 / 1,306 | 0.1% | 0.1% | 1,469 | 100 / 38 / 820 | 3,172 | 15.6% | 25 ms | 0.2% | 48.7 | 4,021 | 9.9% | 5 ms | 0.0 | 25.8 | 0.39 |
| B32-p: WAP + EC, every aggregator publishes | 916 / 1,192 / 1,366 | 0.0% | 0.0% | 3,247 | 221 / 53 / 1,034 | 3,862 | 19.0% | 26 ms | 0.1% | 314.0 | 4,989 | 12.3% | 7 ms | 0.2 | 55.1 | 0.30 |
| B32-s2: WAP + EC, 2 spare requests | 798 / 980 / 1,036 | 0.0% | 0.0% | 1,783 | 121 / 37 / 696 | 3,171 | 15.6% | 30 ms | 0.1% | 184.9 | 4,132 | 10.1% | 5 ms | 0.0 | 36.9 | 0.39 |
| B32-w4: WAP + EC, 4 requests per peer | 414 / 775 / 899 | 0.1% | 0.1% | 912 | 62 / 9 / 313 | 2,439 | 12.0% | 12 ms | 0.4% | 29.5 | 3,486 | 8.6% | 5 ms | 8.7 | 4.9 | 0.42 |
| B32-w64: WAP + EC, 64 requests per peer | 352 / 712 / 876 | 0.0% | 0.0% | 685 | 47 / 3 / 163 | 2,285 | 11.2% | 14 ms | 0.4% | 19.4 | 3,491 | 8.6% | 4 ms | 0.4 | 10.1 | 0.33 |
| B32-a2-s2: WAP + EC, announce to 2 per round, 2 spare requests | 652 / 928 / 1,120 | 0.0% | 0.0% | 579 | 39 / 36 / 850 | 3,029 | 14.9% | 26 ms | 0.7% | 10.6 | 3,813 | 9.4% | 4 ms | 0.0 | 3.3 | 0.39 |
| B32-a2-w64: WAP + EC, announce to 2 per round, 64 requests per peer | 495 / 903 / 1,076 | 0.0% | 0.0% | 454 | 31 / 4 / 649 | 2,811 | 13.8% | 33 ms | 0.7% | 14.9 | 3,537 | 8.7% | 4 ms | 0.0 | 8.9 | 0.36 |
| B32-a6-w4: WAP + EC, announce to 6 per round, 4 requests per peer | 518 / 937 / 1,023 | 0.0% | 0.0% | 812 | 55 / 10 / 587 | 2,837 | 13.9% | 41 ms | 0.5% | 42.7 | 3,685 | 9.1% | 4 ms | 0.6 | 15.1 | 0.40 |
| B32-w4-p: WAP + EC, 4 requests per peer, every aggregator publishes | 410 / 801 / 968 | 0.0% | 0.0% | 1,562 | 106 / 16 / 617 | 3,073 | 15.1% | 14 ms | 0.3% | 29.9 | 4,738 | 11.6% | 8 ms | 10.7 | 9.3 | 0.41 |
| C: Pushes | 1,498 / 1,760 / 1,932 | 0.0% | 0.0% | 3,967 | 270 / 49 / 2,275 | 4,843 | 23.8% | 72 ms | 1.2% | 232.6 | 7,124 | 17.5% | 32 ms | 39.4 | 143.1 | 0.39 |
| C-a2: Pushes, announce to 2 per round | 1,671 / 1,983 / 2,092 | 0.0% | 0.0% | 1,271 | 86 / 51 / 2,736 | 5,092 | 25.0% | 88 ms | 2.6% | 207.3 | 6,753 | 16.6% | 27 ms | 11.4 | 208.6 | 0.35 |
| C32: Pushes + EC | 616 / 832 / 933 | 0.2% | 0.2% | 1,793 | 122 / 11 / 2,039 | 4,193 | 20.6% | 81 ms | 2.1% | 193.9 | 5,738 | 14.1% | 14 ms | 22.8 | 2.6 | 0.46 |
| C32-a2: Pushes + EC, announce to 2 per round | 600 / 841 / 948 | 0.0% | 0.0% | 459 | 31 / 5 / 2,059 | 4,209 | 20.7% | 81 ms | 2.4% | 180.2 | 5,366 | 13.2% | 16 ms | 19.2 | 0.5 | 0.45 |

### Supernode

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D: Gossipsub | 115 / 353 / 496 | 0.0% | 0.0% | n/a | n/a / n/a / n/a | 10,138 | 2.5% | n/a ms | n/a% | 0.0 | 6,850 | 1.7% | n/a ms | 0.0 | n/a | 0.25 |
| D-p: Gossipsub, every aggregator publishes | 109 / 351 / 567 | 0.0% | 0.0% | n/a | n/a / n/a / n/a | 11,340 | 2.8% | n/a ms | n/a% | 0.0 | 7,968 | 2.0% | n/a ms | 0.0 | n/a | 0.26 |
| A: WAP | 925 / 1,313 / 1,499 | 0.0% | 0.0% | 4,119 | 280 / 100 / 2,618 | 6,025 | 1.5% | n/a ms | n/a% | 0.0 | 5,084 | 1.2% | n/a ms | 0.0 | 30.6 | 0.33 |
| A-a2: WAP, announce to 2 per round | 1,027 / 1,378 / 1,521 | 0.1% | 0.1% | 1,073 | 73 / 98 / 2,391 | 5,366 | 1.3% | n/a ms | n/a% | 0.0 | 4,662 | 1.1% | n/a ms | 0.0 | 16.5 | 0.31 |
| A-a6: WAP, announce to 6 per round | 951 / 1,245 / 1,431 | 0.0% | 0.0% | 2,169 | 147 / 99 / 2,525 | 5,640 | 1.4% | n/a ms | n/a% | 0.0 | 4,818 | 1.2% | n/a ms | 0.0 | 25.0 | 0.34 |
| A-p: WAP, every aggregator publishes | 928 / 1,296 / 1,470 | 0.0% | 0.0% | 4,450 | 303 / 108 / 2,881 | 6,454 | 1.6% | n/a ms | n/a% | 0.0 | 5,371 | 1.3% | n/a ms | 0.0 | 31.5 | 0.38 |
| A-w2: WAP, 2 requests per peer | 841 / 1,142 / 1,403 | 0.0% | 0.0% | 3,006 | 204 / 52 / 2,576 | 5,702 | 1.4% | n/a ms | n/a% | 0.0 | 4,730 | 1.2% | n/a ms | 0.0 | 37.0 | 0.33 |
| A-w4: WAP, 4 requests per peer | 734 / 1,041 / 1,251 | 0.0% | 0.0% | 2,269 | 154 / 30 / 2,484 | 5,515 | 1.4% | n/a ms | n/a% | 0.0 | 4,509 | 1.1% | n/a ms | 0.0 | 31.2 | 0.30 |
| A-w64: WAP, 64 requests per peer | 318 / 696 / 912 | 0.0% | 0.0% | 865 | 59 / 4 / 1,873 | 4,559 | 1.1% | n/a ms | n/a% | 0.0 | 3,764 | 0.9% | n/a ms | 0.0 | 21.1 | 0.32 |
| A-w8: WAP, 8 requests per peer | 508 / 963 / 1,062 | 0.0% | 0.0% | 1,709 | 116 / 20 / 2,150 | 5,031 | 1.2% | n/a ms | n/a% | 0.0 | 4,173 | 1.0% | n/a ms | 0.0 | 17.2 | 0.30 |
| A-a2-w64: WAP, announce to 2 per round, 64 requests per peer | 565 / 1,008 / 1,126 | 0.0% | 0.0% | 613 | 42 / 9 / 2,001 | 4,653 | 1.1% | n/a ms | n/a% | 0.0 | 3,985 | 1.0% | n/a ms | 0.0 | 16.9 | 0.31 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 858 / 1,134 / 1,313 | 0.0% | 0.0% | 1,780 | 121 / 52 / 2,496 | 5,478 | 1.3% | n/a ms | n/a% | 0.0 | 4,553 | 1.1% | n/a ms | 0.0 | 31.9 | 0.31 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 726 / 1,052 / 1,173 | 0.0% | 0.0% | 1,389 | 94 / 28 / 2,286 | 5,081 | 1.2% | n/a ms | n/a% | 0.0 | 4,273 | 1.0% | n/a ms | 0.0 | 31.3 | 0.34 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 388 / 832 / 990 | 0.0% | 0.0% | 776 | 53 / 6 / 1,836 | 4,542 | 1.1% | n/a ms | n/a% | 0.0 | 3,862 | 0.9% | n/a ms | 0.0 | 17.1 | 0.31 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 540 / 1,004 / 1,086 | 0.0% | 0.0% | 1,158 | 79 / 17 / 2,116 | 4,870 | 1.2% | n/a ms | n/a% | 0.0 | 4,100 | 1.0% | n/a ms | 0.0 | 20.1 | 0.34 |
| A-w64-p: WAP, 64 requests per peer, every aggregator publishes | 312 / 648 / 824 | 0.0% | 0.0% | 1,321 | 90 / 6 / 3,084 | 5,959 | 1.5% | n/a ms | n/a% | 0.0 | 4,665 | 1.1% | n/a ms | 0.0 | 15.0 | 0.29 |
| B32: WAP + EC | 618 / 1,015 / 1,116 | 0.0% | 0.0% | 1,986 | 135 / 37 / 1,924 | 4,951 | 1.2% | n/a ms | n/a% | 0.0 | 4,233 | 1.0% | n/a ms | 0.0 | 12.1 | 0.32 |
| B32-a2: WAP + EC, announce to 2 per round | 604 / 1,114 / 1,202 | 0.0% | 0.0% | 681 | 46 / 36 / 1,777 | 4,529 | 1.1% | n/a ms | n/a% | 0.0 | 3,993 | 1.0% | n/a ms | 0.0 | 5.0 | 0.37 |
| B32-a6: WAP + EC, announce to 6 per round | 535 / 1,049 / 1,119 | 0.1% | 0.1% | 1,143 | 78 / 35 / 1,786 | 4,600 | 1.1% | n/a ms | n/a% | 0.0 | 3,998 | 1.0% | n/a ms | 0.0 | 8.1 | 0.32 |
| B32-p: WAP + EC, every aggregator publishes | 683 / 1,021 / 1,185 | 0.0% | 0.0% | 2,552 | 174 / 48 / 2,557 | 5,785 | 1.4% | n/a ms | n/a% | 0.0 | 4,799 | 1.2% | n/a ms | 0.0 | 13.5 | 0.27 |
| B32-s2: WAP + EC, 2 spare requests | 386 / 845 / 939 | 0.0% | 0.0% | 1,447 | 98 / 33 / 1,676 | 4,559 | 1.1% | n/a ms | n/a% | 0.0 | 3,930 | 1.0% | n/a ms | 0.0 | 4.9 | 0.34 |
| B32-w4: WAP + EC, 4 requests per peer | 288 / 506 / 795 | 0.1% | 0.1% | 845 | 57 / 8 / 1,452 | 4,113 | 1.0% | n/a ms | n/a% | 0.0 | 3,457 | 0.8% | n/a ms | 0.0 | 0.8 | 0.34 |
| B32-w64: WAP + EC, 64 requests per peer | 304 / 607 / 722 | 0.0% | 0.0% | 683 | 46 / 2 / 1,567 | 4,215 | 1.0% | n/a ms | n/a% | 0.0 | 3,511 | 0.9% | n/a ms | 0.0 | 1.2 | 0.29 |
| B32-a2-s2: WAP + EC, announce to 2 per round, 2 spare requests | 486 / 787 / 931 | 0.0% | 0.0% | 524 | 36 / 34 / 1,649 | 4,383 | 1.1% | n/a ms | n/a% | 0.0 | 3,859 | 0.9% | n/a ms | 0.0 | 0.5 | 0.34 |
| B32-a2-w64: WAP + EC, announce to 2 per round, 64 requests per peer | 412 / 816 / 999 | 0.0% | 0.0% | 434 | 30 / 4 / 1,460 | 4,157 | 1.0% | n/a ms | n/a% | 0.0 | 3,630 | 0.9% | n/a ms | 0.0 | 4.5 | 0.27 |
| B32-a6-w4: WAP + EC, announce to 6 per round, 4 requests per peer | 369 / 842 / 967 | 0.0% | 0.0% | 711 | 48 / 9 / 1,504 | 4,201 | 1.0% | n/a ms | n/a% | 0.0 | 3,616 | 0.9% | n/a ms | 0.0 | 4.8 | 0.36 |
| B32-w4-p: WAP + EC, 4 requests per peer, every aggregator publishes | 287 / 540 / 830 | 0.0% | 0.0% | 1,484 | 101 / 15 / 2,585 | 5,589 | 1.4% | n/a ms | n/a% | 0.0 | 4,515 | 1.1% | n/a ms | 0.0 | 1.3 | 0.28 |
| C: Pushes | 520 / 964 / 1,171 | 0.0% | 0.0% | 2,329 | 158 / 47 / 4,506 | 7,706 | 1.9% | n/a ms | n/a% | 0.0 | 6,347 | 1.6% | n/a ms | 0.0 | 2.1 | 0.30 |
| C-a2: Pushes, announce to 2 per round | 651 / 1,080 / 1,403 | 0.0% | 0.0% | 796 | 54 / 46 / 4,542 | 7,559 | 1.9% | n/a ms | n/a% | 0.0 | 6,388 | 1.6% | n/a ms | 0.0 | 1.1 | 0.33 |
| C32: Pushes + EC | 240 / 331 / 425 | 0.2% | 0.2% | 911 | 62 / 11 / 3,356 | 6,218 | 1.5% | n/a ms | n/a% | 0.0 | 5,339 | 1.3% | n/a ms | 0.0 | 0.0 | 0.28 |
| C32-a2: Pushes + EC, announce to 2 per round | 262 / 370 / 666 | 0.0% | 0.0% | 334 | 23 / 7 / 3,149 | 5,888 | 1.4% | n/a ms | n/a% | 0.0 | 5,145 | 1.3% | n/a ms | 0.0 | 0.0 | 0.31 |

### All nodes

Time for a node to hold a verified aggregate of a committee, in ms after the first aggregator of the committee
published, over the nodes that did not publish for it and came to hold one. Bytes and
messages are what a node sends per slot, as the engine counts them. Uplink and downlink: every beacon-to-beacon
byte against the rate of the node, and the packets its queue dropped, over 32 slots that start a few seconds
after the window. Backlog: the time the queue would take to drain at that rate, sampled four times a second; long is over 100 ms.
It is not the time a packet waits: netem also holds the packets it delays.

| Arm | Held, p50 / p95 / p99 | Not held when the next slot starts | Never held | Announcements sent per slot | kB sent per slot: announcements / requests / chunks | Uplink: kB per slot | used | backlog, worst p95 | long backlog | packets dropped per slot | Downlink: kB per slot | used | backlog, worst p95 | packets dropped per slot | Request timeouts per slot | Block applied, s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D: Gossipsub | 172 / 2,278 / 4,608 | 1.1% | 0.0% | n/a | n/a / n/a / n/a | 8,861 | 19.5% | 574 ms | 36.1% | 21.1 | 8,827 | 16.5% | 371 ms | 18.0 | n/a | 0.28 |
| D-p: Gossipsub, every aggregator publishes | 170 / 2,147 / 4,339 | 0.7% | 0.0% | n/a | n/a / n/a / n/a | 9,680 | 19.5% | 581 ms | 34.4% | 19.8 | 9,645 | 16.6% | 346 ms | 19.1 | n/a | 0.30 |
| A: WAP | 1,005 / 2,965 / 3,169 | 0.0% | 0.0% | 4,197 | 285 / 113 / 2,072 | 5,298 | 11.4% | 213 ms | 7.9% | 434.2 | 5,291 | 7.4% | 96 ms | 8.2 | 235.4 | 0.39 |
| A-a2: WAP, announce to 2 per round | 1,109 / 2,529 / 2,742 | 0.1% | 0.1% | 1,196 | 81 / 105 / 1,956 | 4,750 | 10.2% | 251 ms | 6.6% | 98.4 | 4,744 | 6.4% | 77 ms | 8.1 | 129.2 | 0.34 |
| A-a6: WAP, announce to 6 per round | 1,028 / 2,795 / 3,020 | 0.0% | 0.0% | 2,362 | 161 / 110 / 2,029 | 4,993 | 10.9% | 211 ms | 7.4% | 245.2 | 4,984 | 6.9% | 88 ms | 9.0 | 198.9 | 0.36 |
| A-p: WAP, every aggregator publishes | 1,005 / 3,093 / 3,305 | 0.0% | 0.0% | 4,538 | 309 / 124 / 2,266 | 5,633 | 11.6% | 186 ms | 6.7% | 482.8 | 5,621 | 8.0% | 99 ms | 12.9 | 274.3 | 0.39 |
| A-w2: WAP, 2 requests per peer | 927 / 2,440 / 2,763 | 0.0% | 0.0% | 3,052 | 208 / 64 / 2,050 | 5,046 | 10.9% | 170 ms | 8.0% | 318.8 | 5,034 | 7.4% | 102 ms | 12.3 | 265.8 | 0.36 |
| A-w4: WAP, 4 requests per peer | 839 / 1,923 / 2,402 | 0.0% | 0.0% | 2,314 | 157 / 37 / 1,958 | 4,799 | 9.9% | 172 ms | 6.7% | 210.8 | 4,788 | 7.1% | 103 ms | 14.1 | 213.7 | 0.33 |
| A-w64: WAP, 64 requests per peer | 379 / 969 / 1,242 | 0.0% | 0.0% | 916 | 62 / 4 / 1,371 | 3,864 | 7.3% | 400 ms | 6.2% | 9.6 | 3,859 | 5.2% | 62 ms | 9.0 | 75.1 | 0.34 |
| A-w8: WAP, 8 requests per peer | 677 / 1,396 / 1,701 | 0.0% | 0.0% | 1,751 | 119 / 23 / 1,658 | 4,321 | 8.7% | 294 ms | 5.9% | 109.2 | 4,307 | 6.0% | 71 ms | 20.4 | 100.8 | 0.40 |
| A-a2-w64: WAP, announce to 2 per round, 64 requests per peer | 616 / 1,159 / 1,377 | 0.0% | 0.0% | 633 | 43 / 10 / 1,594 | 4,032 | 8.5% | 289 ms | 7.3% | 24.7 | 4,028 | 5.3% | 72 ms | 1.4 | 56.2 | 0.36 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 941 / 2,334 / 2,613 | 0.0% | 0.0% | 1,920 | 131 / 62 / 2,008 | 4,783 | 9.8% | 198 ms | 6.5% | 186.3 | 4,773 | 6.9% | 100 ms | 12.0 | 227.9 | 0.32 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 845 / 1,753 / 2,121 | 0.0% | 0.0% | 1,487 | 101 / 32 / 1,822 | 4,470 | 9.5% | 185 ms | 7.3% | 131.5 | 4,462 | 6.3% | 69 ms | 8.7 | 167.0 | 0.40 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 458 / 1,003 / 1,227 | 0.0% | 0.0% | 823 | 56 / 6 / 1,415 | 3,926 | 8.2% | 335 ms | 7.7% | 19.9 | 3,923 | 5.2% | 49 ms | 4.2 | 60.4 | 0.34 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 670 / 1,367 / 1,660 | 0.0% | 0.0% | 1,232 | 84 / 19 / 1,670 | 4,226 | 8.8% | 221 ms | 7.0% | 78.1 | 4,221 | 5.8% | 76 ms | 5.8 | 93.5 | 0.37 |
| A-w64-p: WAP, 64 requests per peer, every aggregator publishes | 373 / 1,192 / 1,584 | 0.0% | 0.0% | 1,437 | 98 / 7 / 2,255 | 4,924 | 8.4% | 371 ms | 6.1% | 7.7 | 4,897 | 7.1% | 95 ms | 24.2 | 151.9 | 0.35 |
| B32: WAP + EC | 819 / 1,528 / 1,702 | 0.0% | 0.0% | 2,075 | 141 / 40 / 1,512 | 4,344 | 9.3% | 235 ms | 6.6% | 204.3 | 4,341 | 5.9% | 55 ms | 5.2 | 66.5 | 0.33 |
| B32-a2: WAP + EC, announce to 2 per round | 750 / 1,359 / 1,483 | 0.0% | 0.0% | 731 | 50 / 38 / 1,432 | 4,013 | 9.0% | 284 ms | 7.5% | 52.4 | 4,013 | 5.2% | 47 ms | 0.6 | 28.9 | 0.41 |
| B32-a6: WAP + EC, announce to 6 per round | 781 / 1,423 / 1,589 | 0.1% | 0.1% | 1,266 | 86 / 38 / 1,417 | 4,072 | 9.3% | 274 ms | 8.6% | 121.4 | 4,071 | 5.5% | 53 ms | 1.1 | 44.7 | 0.34 |
| B32-p: WAP + EC, every aggregator publishes | 833 / 1,681 / 1,902 | 0.0% | 0.0% | 2,672 | 182 / 54 / 1,990 | 5,005 | 10.0% | 149 ms | 5.5% | 288.8 | 4,998 | 7.0% | 81 ms | 9.8 | 115.9 | 0.29 |
| B32-s2: WAP + EC, 2 spare requests | 516 / 1,354 / 1,514 | 0.0% | 0.0% | 1,513 | 103 / 36 / 1,324 | 4,015 | 8.8% | 200 ms | 6.3% | 172.0 | 4,013 | 5.4% | 41 ms | 3.2 | 46.2 | 0.37 |
| B32-w4: WAP + EC, 4 requests per peer | 367 / 871 / 1,030 | 0.1% | 0.1% | 895 | 61 / 9 / 1,076 | 3,534 | 7.2% | 413 ms | 5.6% | 17.7 | 3,520 | 4.7% | 53 ms | 20.4 | 13.9 | 0.37 |
| B32-w64: WAP + EC, 64 requests per peer | 347 / 825 / 1,030 | 0.0% | 0.0% | 727 | 49 / 3 / 1,126 | 3,572 | 7.0% | 428 ms | 6.4% | 8.5 | 3,565 | 4.8% | 58 ms | 9.8 | 17.0 | 0.32 |
| B32-a2-s2: WAP + EC, announce to 2 per round, 2 spare requests | 584 / 1,309 / 1,422 | 0.0% | 0.0% | 567 | 39 / 36 / 1,332 | 3,875 | 8.8% | 206 ms | 7.2% | 51.0 | 3,875 | 5.0% | 41 ms | 0.4 | 24.9 | 0.36 |
| B32-a2-w64: WAP + EC, announce to 2 per round, 64 requests per peer | 461 / 946 / 1,143 | 0.0% | 0.0% | 445 | 30 / 4 / 1,159 | 3,650 | 8.0% | 320 ms | 8.6% | 21.0 | 3,648 | 4.8% | 62 ms | 1.5 | 13.4 | 0.32 |
| B32-a6-w4: WAP + EC, announce to 6 per round, 4 requests per peer | 434 / 968 / 1,145 | 0.0% | 0.0% | 760 | 52 / 9 / 1,173 | 3,668 | 7.8% | 313 ms | 6.3% | 36.2 | 3,664 | 4.8% | 43 ms | 6.5 | 17.7 | 0.38 |
| B32-w4-p: WAP + EC, 4 requests per peer, every aggregator publishes | 364 / 967 / 1,344 | 0.0% | 0.0% | 1,565 | 106 / 16 / 1,917 | 4,686 | 8.3% | 366 ms | 4.8% | 20.5 | 4,663 | 6.4% | 88 ms | 34.4 | 29.9 | 0.32 |
| C: Pushes | 625 / 4,076 / 4,475 | 0.4% | 0.0% | 3,110 | 211 / 54 / 3,707 | 6,696 | 14.3% | 334 ms | 24.1% | 156.1 | 6,685 | 9.5% | 127 ms | 10.9 | 144.0 | 0.34 |
| C-a2: Pushes, announce to 2 per round | 792 / 4,249 / 4,634 | 1.0% | 0.0% | 1,085 | 74 / 56 / 3,829 | 6,599 | 14.0% | 360 ms | 22.4% | 122.7 | 6,592 | 9.0% | 124 ms | 5.6 | 185.5 | 0.35 |
| C32: Pushes + EC | 267 / 1,611 / 2,088 | 0.2% | 0.2% | 1,353 | 92 / 11 / 2,858 | 5,455 | 11.9% | 346 ms | 18.1% | 117.9 | 5,450 | 7.2% | 78 ms | 7.2 | 13.3 | 0.35 |
| C32-a2: Pushes + EC, announce to 2 per round | 294 / 1,594 / 1,970 | 0.0% | 0.0% | 434 | 29 / 7 / 2,719 | 5,227 | 11.9% | 368 ms | 19.2% | 109.9 | 5,221 | 6.9% | 78 ms | 6.2 | 4.9 | 0.33 |

### The uplink of a small node, second by second

Packets a small node offers its uplink in each second of the slot, per slot, and in brackets the share the queue
drops. Aggregates are due 7.2 s into the slot, blocks at its start. Sent packets and dropped ones are counted as
the kernel counts them, and the samples carry whole seconds, so a second is approximate.

| Arm | 0 s | 1 s | 2 s | 3 s | 4 s | 5 s | 6 s | 7 s | 8 s | 9 s | 10 s | 11 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D: Gossipsub | 718 (2%) | 760 (5%) | 752 (2%) | 677 (1%) | 547 (1%) | 405 (0%) | 318 (0%) | 528 (0%) | 757 (1%) | 789 (1%) | 753 (1%) | 724 (1%) |
| D-p: Gossipsub, every aggregator publishes | 691 (2%) | 751 (5%) | 714 (1%) | 670 (1%) | 543 (1%) | 404 (0%) | 312 (1%) | 556 (1%) | 782 (1%) | 803 (1%) | 746 (1%) | 717 (1%) |
| A: WAP | 503 (0%) | 705 (0%) | 328 (0%) | 139 (0%) | 83 (0%) | 79 (0%) | 97 (0%) | 2,262 (42%) | 3,861 (36%) | 2,335 (2%) | 910 (0%) | 150 (0%) |
| A-a2: WAP, announce to 2 per round | 529 (0%) | 677 (0%) | 262 (0%) | 113 (0%) | 80 (0%) | 77 (0%) | 94 (0%) | 900 (15%) | 2,658 (18%) | 2,273 (1%) | 367 (0%) | 80 (0%) |
| A-a6: WAP, announce to 6 per round | 508 (0%) | 701 (0%) | 301 (0%) | 126 (0%) | 80 (0%) | 76 (0%) | 93 (0%) | 1,510 (33%) | 3,304 (29%) | 2,294 (2%) | 713 (0%) | 116 (0%) |
| A-p: WAP, every aggregator publishes | 504 (0%) | 698 (0%) | 252 (0%) | 121 (0%) | 88 (0%) | 88 (0%) | 101 (0%) | 2,358 (43%) | 4,010 (38%) | 2,393 (3%) | 1,166 (0%) | 273 (0%) |
| A-w2: WAP, 2 requests per peer | 536 (0%) | 677 (0%) | 292 (0%) | 139 (0%) | 91 (0%) | 81 (0%) | 98 (0%) | 2,065 (40%) | 3,098 (29%) | 1,877 (0%) | 690 (0%) | 118 (0%) |
| A-w4: WAP, 4 requests per peer | 537 (0%) | 643 (0%) | 292 (0%) | 134 (0%) | 86 (0%) | 80 (0%) | 97 (0%) | 1,854 (32%) | 2,899 (19%) | 1,330 (0%) | 394 (0%) | 99 (0%) |
| A-w64: WAP, 64 requests per peer | 460 (1%) | 718 (2%) | 322 (0%) | 117 (0%) | 75 (0%) | 73 (0%) | 93 (1%) | 1,516 (1%) | 1,423 (0%) | 150 (0%) | 85 (0%) | 74 (0%) |
| A-w8: WAP, 8 requests per peer | 515 (0%) | 681 (0%) | 323 (0%) | 136 (0%) | 84 (0%) | 76 (0%) | 90 (0%) | 1,700 (19%) | 2,685 (10%) | 540 (0%) | 91 (0%) | 71 (0%) |
| A-a2-w64: WAP, announce to 2 per round, 64 requests per peer | 545 (0%) | 703 (1%) | 328 (0%) | 142 (0%) | 82 (0%) | 83 (0%) | 99 (0%) | 833 (10%) | 1,831 (3%) | 251 (0%) | 77 (0%) | 81 (0%) |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | 552 (0%) | 673 (0%) | 229 (0%) | 93 (0%) | 75 (0%) | 75 (0%) | 90 (0%) | 1,414 (34%) | 2,792 (22%) | 1,742 (0%) | 475 (0%) | 89 (0%) |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | 570 (0%) | 661 (0%) | 256 (0%) | 113 (0%) | 85 (0%) | 80 (0%) | 99 (0%) | 1,377 (31%) | 2,535 (13%) | 1,087 (0%) | 178 (0%) | 82 (0%) |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | 509 (1%) | 741 (2%) | 386 (0%) | 113 (0%) | 75 (0%) | 74 (0%) | 96 (1%) | 1,214 (5%) | 1,588 (1%) | 148 (0%) | 77 (0%) | 75 (0%) |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | 528 (0%) | 685 (0%) | 319 (0%) | 124 (0%) | 75 (0%) | 74 (0%) | 91 (0%) | 1,294 (24%) | 2,342 (6%) | 473 (0%) | 79 (0%) | 74 (0%) |
| A-w64-p: WAP, 64 requests per peer, every aggregator publishes | 484 (1%) | 737 (2%) | 375 (0%) | 125 (0%) | 76 (0%) | 71 (0%) | 87 (0%) | 1,529 (0%) | 2,324 (0%) | 1,154 (0%) | 160 (0%) | 79 (0%) |
| B32: WAP + EC | 552 (0%) | 674 (0%) | 304 (0%) | 127 (0%) | 80 (0%) | 76 (0%) | 97 (0%) | 2,097 (33%) | 2,859 (17%) | 737 (0%) | 89 (0%) | 76 (0%) |
| B32-a2: WAP + EC, announce to 2 per round | 550 (0%) | 703 (0%) | 316 (0%) | 128 (0%) | 83 (0%) | 81 (0%) | 96 (0%) | 1,067 (16%) | 2,449 (6%) | 384 (0%) | 79 (0%) | 77 (0%) |
| B32-a6: WAP + EC, announce to 6 per round | 578 (0%) | 730 (0%) | 362 (0%) | 159 (0%) | 83 (0%) | 75 (0%) | 95 (1%) | 1,641 (29%) | 2,610 (11%) | 451 (0%) | 79 (0%) | 75 (0%) |
| B32-p: WAP + EC, every aggregator publishes | 558 (0%) | 698 (0%) | 258 (0%) | 116 (0%) | 81 (0%) | 81 (0%) | 98 (0%) | 2,190 (35%) | 3,380 (25%) | 1,613 (0%) | 227 (0%) | 80 (0%) |
| B32-s2: WAP + EC, 2 spare requests | 529 (0%) | 684 (0%) | 294 (0%) | 111 (0%) | 79 (0%) | 78 (0%) | 96 (0%) | 2,115 (33%) | 2,264 (11%) | 387 (0%) | 82 (0%) | 77 (0%) |
| B32-w4: WAP + EC, 4 requests per peer | 475 (0%) | 699 (1%) | 337 (0%) | 133 (0%) | 81 (0%) | 78 (0%) | 94 (0%) | 1,686 (5%) | 1,142 (0%) | 81 (0%) | 79 (0%) | 78 (0%) |
| B32-w64: WAP + EC, 64 requests per peer | 475 (1%) | 737 (2%) | 340 (0%) | 122 (0%) | 77 (0%) | 76 (0%) | 98 (0%) | 1,476 (1%) | 1,025 (0%) | 94 (0%) | 77 (0%) | 76 (0%) |
| B32-a2-s2: WAP + EC, announce to 2 per round, 2 spare requests | 524 (0%) | 712 (0%) | 342 (0%) | 132 (0%) | 83 (0%) | 80 (0%) | 98 (0%) | 1,095 (19%) | 2,232 (6%) | 282 (0%) | 82 (0%) | 83 (0%) |
| B32-a2-w64: WAP + EC, announce to 2 per round, 64 requests per peer | 539 (1%) | 761 (3%) | 353 (0%) | 141 (0%) | 69 (0%) | 67 (0%) | 88 (0%) | 986 (7%) | 1,173 (2%) | 91 (0%) | 68 (0%) | 69 (0%) |
| B32-a6-w4: WAP + EC, announce to 6 per round, 4 requests per peer | 516 (1%) | 737 (1%) | 295 (0%) | 107 (0%) | 76 (0%) | 75 (0%) | 89 (0%) | 1,267 (13%) | 1,425 (1%) | 153 (3%) | 77 (0%) | 75 (0%) |
| B32-w4-p: WAP + EC, 4 requests per peer, every aggregator publishes | 478 (0%) | 650 (1%) | 323 (0%) | 126 (0%) | 78 (0%) | 75 (0%) | 93 (0%) | 1,636 (4%) | 2,531 (1%) | 612 (0%) | 79 (0%) | 76 (0%) |
| C: Pushes | 856 (0%) | 790 (1%) | 376 (0%) | 139 (0%) | 76 (0%) | 73 (0%) | 93 (1%) | 751 (39%) | 1,298 (19%) | 1,332 (14%) | 1,083 (5%) | 1,076 (1%) |
| C-a2: Pushes, announce to 2 per round | 823 (0%) | 765 (0%) | 281 (0%) | 110 (0%) | 73 (0%) | 73 (0%) | 91 (1%) | 686 (37%) | 1,220 (16%) | 1,098 (10%) | 1,013 (4%) | 1,075 (1%) |
| C32: Pushes + EC | 539 (0%) | 641 (0%) | 195 (0%) | 107 (0%) | 85 (0%) | 81 (0%) | 97 (0%) | 781 (39%) | 1,274 (16%) | 1,027 (7%) | 861 (1%) | 300 (0%) |
| C32-a2: Pushes + EC, announce to 2 per round | 552 (0%) | 707 (0%) | 297 (0%) | 130 (0%) | 87 (0%) | 78 (0%) | 95 (1%) | 750 (38%) | 1,278 (18%) | 939 (4%) | 625 (0%) | 133 (0%) |

### Chunk by chunk

When a node holds its first, 16th, 32nd ... chunk of the first aggregate of a committee: median, in ms after the
aggregator published. A plain proof needs all 64 chunks, a coded one any 32, and a node stops asking then.

| Arm | Class | Chunk 1 | Chunk 16 | Chunk 32 | Chunk 48 | Chunk 56 | Chunk 64 | Proof rebuilt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A: WAP | Small | 93 | 425 | 1,463 | 1,973 | 2,240 | 2,857 | 2,857 |
| A: WAP | Large | 73 | 302 | 515 | 645 | 744 | 1,212 | 1,212 |
| A: WAP | Supernode | 63 | 195 | 280 | 396 | 480 | 930 | 930 |
| A-a2: WAP, announce to 2 per round | Small | 92 | 542 | 1,267 | 1,708 | 1,940 | 2,417 | 2,417 |
| A-a2: WAP, announce to 2 per round | Large | 72 | 360 | 540 | 657 | 723 | 1,172 | 1,172 |
| A-a2: WAP, announce to 2 per round | Supernode | 63 | 288 | 403 | 508 | 591 | 1,031 | 1,031 |
| A-a6: WAP, announce to 6 per round | Small | 92 | 468 | 1,366 | 1,874 | 2,126 | 2,691 | 2,691 |
| A-a6: WAP, announce to 6 per round | Large | 73 | 318 | 518 | 632 | 730 | 1,108 | 1,109 |
| A-a6: WAP, announce to 6 per round | Supernode | 63 | 221 | 302 | 417 | 501 | 956 | 956 |
| A-p: WAP, every aggregator publishes | Small | 92 | 420 | 1,513 | 2,024 | 2,319 | 3,004 | 3,004 |
| A-p: WAP, every aggregator publishes | Large | 73 | 299 | 517 | 642 | 739 | 1,257 | 1,257 |
| A-p: WAP, every aggregator publishes | Supernode | 64 | 193 | 275 | 393 | 478 | 929 | 929 |
| A-w2: WAP, 2 requests per peer | Small | 93 | 366 | 787 | 1,392 | 1,651 | 2,253 | 2,253 |
| A-w2: WAP, 2 requests per peer | Large | 67 | 267 | 416 | 547 | 684 | 1,020 | 1,020 |
| A-w2: WAP, 2 requests per peer | Supernode | 63 | 171 | 253 | 362 | 435 | 855 | 855 |
| A-w4: WAP, 4 requests per peer | Small | 95 | 348 | 633 | 927 | 1,170 | 1,733 | 1,733 |
| A-w4: WAP, 4 requests per peer | Large | 73 | 245 | 351 | 475 | 548 | 926 | 926 |
| A-w4: WAP, 4 requests per peer | Supernode | 65 | 163 | 244 | 306 | 378 | 759 | 759 |
| A-w64: WAP, 64 requests per peer | Small | 95 | 375 | 520 | 665 | 737 | 810 | 810 |
| A-w64: WAP, 64 requests per peer | Large | 74 | 249 | 308 | 348 | 366 | 386 | 386 |
| A-w64: WAP, 64 requests per peer | Supernode | 64 | 197 | 264 | 292 | 305 | 320 | 320 |
| A-w8: WAP, 8 requests per peer | Small | 97 | 391 | 621 | 793 | 889 | 1,223 | 1,223 |
| A-w8: WAP, 8 requests per peer | Large | 75 | 229 | 296 | 398 | 467 | 746 | 747 |
| A-w8: WAP, 8 requests per peer | Supernode | 63 | 155 | 230 | 284 | 325 | 517 | 517 |
| A-a2-w64: WAP, announce to 2 per round, 64 requests per peer | Small | 92 | 393 | 540 | 685 | 780 | 940 | 940 |
| A-a2-w64: WAP, announce to 2 per round, 64 requests per peer | Large | 73 | 286 | 378 | 476 | 539 | 653 | 653 |
| A-a2-w64: WAP, announce to 2 per round, 64 requests per peer | Supernode | 63 | 244 | 330 | 411 | 469 | 573 | 573 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | Small | 92 | 404 | 836 | 1,324 | 1,580 | 2,135 | 2,135 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | Large | 73 | 283 | 451 | 586 | 688 | 1,025 | 1,025 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | Supernode | 63 | 196 | 281 | 388 | 463 | 868 | 868 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | Small | 92 | 373 | 564 | 894 | 1,115 | 1,588 | 1,588 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | Large | 72 | 251 | 371 | 502 | 581 | 922 | 922 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | Supernode | 63 | 179 | 257 | 335 | 403 | 739 | 739 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | Small | 94 | 373 | 497 | 645 | 736 | 834 | 834 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | Large | 74 | 252 | 321 | 386 | 418 | 474 | 474 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | Supernode | 63 | 195 | 270 | 320 | 343 | 392 | 392 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | Small | 93 | 349 | 502 | 721 | 891 | 1,221 | 1,221 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | Large | 74 | 232 | 311 | 422 | 510 | 787 | 787 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | Supernode | 64 | 177 | 256 | 322 | 381 | 548 | 548 |
| A-w64-p: WAP, 64 requests per peer, every aggregator publishes | Small | 95 | 371 | 530 | 693 | 786 | 890 | 890 |
| A-w64-p: WAP, 64 requests per peer, every aggregator publishes | Large | 75 | 245 | 301 | 339 | 355 | 376 | 376 |
| A-w64-p: WAP, 64 requests per peer, every aggregator publishes | Supernode | 63 | 191 | 260 | 287 | 298 | 312 | 312 |
| B32: WAP + EC | Small | 97 | 579 | 1,452 |  |  |  | 1,452 |
| B32: WAP + EC | Large | 74 | 318 | 884 |  |  |  | 885 |
| B32: WAP + EC | Supernode | 64 | 199 | 638 |  |  |  | 639 |
| B32-a2: WAP + EC, announce to 2 per round | Small | 94 | 625 | 1,291 |  |  |  | 1,292 |
| B32-a2: WAP + EC, announce to 2 per round | Large | 73 | 384 | 900 |  |  |  | 900 |
| B32-a2: WAP + EC, announce to 2 per round | Supernode | 64 | 290 | 612 |  |  |  | 613 |
| B32-a6: WAP + EC, announce to 6 per round | Small | 95 | 516 | 1,340 |  |  |  | 1,341 |
| B32-a6: WAP + EC, announce to 6 per round | Large | 74 | 333 | 885 |  |  |  | 886 |
| B32-a6: WAP + EC, announce to 6 per round | Supernode | 65 | 227 | 544 |  |  |  | 545 |
| B32-p: WAP + EC, every aggregator publishes | Small | 96 | 538 | 1,611 |  |  |  | 1,611 |
| B32-p: WAP + EC, every aggregator publishes | Large | 74 | 321 | 924 |  |  |  | 924 |
| B32-p: WAP + EC, every aggregator publishes | Supernode | 65 | 196 | 684 |  |  |  | 685 |
| B32-s2: WAP + EC, 2 spare requests | Small | 98 | 529 | 1,276 |  |  |  | 1,277 |
| B32-s2: WAP + EC, 2 spare requests | Large | 74 | 323 | 797 |  |  |  | 798 |
| B32-s2: WAP + EC, 2 spare requests | Supernode | 65 | 200 | 389 |  |  |  | 390 |
| B32-w4: WAP + EC, 4 requests per peer | Small | 102 | 487 | 785 |  |  |  | 785 |
| B32-w4: WAP + EC, 4 requests per peer | Large | 76 | 241 | 414 |  |  |  | 414 |
| B32-w4: WAP + EC, 4 requests per peer | Supernode | 64 | 171 | 287 |  |  |  | 288 |
| B32-w64: WAP + EC, 64 requests per peer | Small | 104 | 434 | 722 |  |  |  | 722 |
| B32-w64: WAP + EC, 64 requests per peer | Large | 74 | 288 | 351 |  |  |  | 352 |
| B32-w64: WAP + EC, 64 requests per peer | Supernode | 64 | 242 | 304 |  |  |  | 305 |
| B32-a2-s2: WAP + EC, announce to 2 per round, 2 spare requests | Small | 93 | 652 | 1,252 |  |  |  | 1,252 |
| B32-a2-s2: WAP + EC, announce to 2 per round, 2 spare requests | Large | 74 | 392 | 653 |  |  |  | 653 |
| B32-a2-s2: WAP + EC, announce to 2 per round, 2 spare requests | Supernode | 65 | 293 | 487 |  |  |  | 488 |
| B32-a2-w64: WAP + EC, announce to 2 per round, 64 requests per peer | Small | 95 | 455 | 711 |  |  |  | 711 |
| B32-a2-w64: WAP + EC, announce to 2 per round, 64 requests per peer | Large | 73 | 309 | 494 |  |  |  | 495 |
| B32-a2-w64: WAP + EC, announce to 2 per round, 64 requests per peer | Supernode | 64 | 258 | 413 |  |  |  | 414 |
| B32-a6-w4: WAP + EC, announce to 6 per round, 4 requests per peer | Small | 100 | 448 | 839 |  |  |  | 839 |
| B32-a6-w4: WAP + EC, announce to 6 per round, 4 requests per peer | Large | 76 | 282 | 517 |  |  |  | 517 |
| B32-a6-w4: WAP + EC, announce to 6 per round, 4 requests per peer | Supernode | 67 | 193 | 370 |  |  |  | 371 |
| B32-w4-p: WAP + EC, 4 requests per peer, every aggregator publishes | Small | 103 | 483 | 824 |  |  |  | 824 |
| B32-w4-p: WAP + EC, 4 requests per peer, every aggregator publishes | Large | 75 | 230 | 410 |  |  |  | 411 |
| B32-w4-p: WAP + EC, 4 requests per peer, every aggregator publishes | Supernode | 63 | 172 | 286 |  |  |  | 287 |
| C: Pushes | Small | 144 | 479 | 1,147 | 1,604 | 2,751 | 3,909 | 3,909 |
| C: Pushes | Large | 89 | 231 | 418 | 712 | 980 | 1,504 | 1,504 |
| C: Pushes | Supernode | 65 | 131 | 217 | 272 | 316 | 521 | 522 |
| C-a2: Pushes, announce to 2 per round | Small | 147 | 441 | 1,111 | 2,151 | 3,245 | 4,063 | 4,063 |
| C-a2: Pushes, announce to 2 per round | Large | 82 | 203 | 388 | 827 | 1,207 | 1,674 | 1,674 |
| C-a2: Pushes, announce to 2 per round | Supernode | 63 | 131 | 246 | 331 | 396 | 656 | 656 |
| C32: Pushes + EC | Small | 183 | 841 | 1,438 |  |  |  | 1,438 |
| C32: Pushes + EC | Large | 111 | 286 | 616 |  |  |  | 616 |
| C32: Pushes + EC | Supernode | 65 | 142 | 238 |  |  |  | 239 |
| C32-a2: Pushes + EC, announce to 2 per round | Small | 175 | 822 | 1,427 |  |  |  | 1,428 |
| C32-a2: Pushes + EC, announce to 2 per round | Large | 110 | 282 | 599 |  |  |  | 600 |
| C32-a2: Pushes + EC, announce to 2 per round | Supernode | 65 | 138 | 260 |  |  |  | 261 |

### Announce and pull (WAP): the announce cap (2 peers per round) and the erasure coding

Change against the first row of a table in brackets. Runs per row: 3, 3, 3, 3.

Small.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 2,853 | 3,187 | 0.0% | 3,653 | 2,934 | 2,409.2 | 1,295.6 |
| Plain chunks, 2 per round | 2,417 (-15%) | 2,767 (-13%) | 0.1% | 1,788 (-51%) | 2,577 (-12%) | 642.8 (-73%) | 752.2 (-42%) |
| Erasure coding, every peer | 1,452 (-49%) | 1,718 (-46%) | 0.0% | 2,077 (-43%) | 2,416 (-18%) | 1,180.0 (-51%) | 348.0 (-73%) |
| Erasure coding, 2 per round | 1,292 (-55%) | 1,508 (-53%) | 0.0% | 925 (-75%) | 2,375 (-19%) | 330.9 (-86%) | 156.2 (-88%) |

Large.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,212 | 1,752 | 0.0% | 5,107 | 4,275 | 485.7 | 130.4 |
| Plain chunks, 2 per round | 1,172 (-3%) | 1,537 (-12%) | 0.1% | 1,181 (-77%) | 4,049 (-5%) | 13.0 (-97%) | 32.2 (-75%) |
| Erasure coding, every peer | 880 (-27%) | 1,133 (-35%) | 0.0% | 2,488 (-51%) | 3,441 (-19%) | 181.8 (-63%) | 38.6 (-70%) |
| Erasure coding, 2 per round | 898 (-26%) | 1,221 (-30%) | 0.0% | 766 (-85%) | 3,247 (-24%) | 18.2 (-96%) | 12.9 (-90%) |

Supernode.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 925 | 1,313 | 0.0% | 4,119 | 6,025 | 0.0 | 30.6 |
| Plain chunks, 2 per round | 1,027 (+11%) | 1,378 (+5%) | 0.1% | 1,073 (-74%) | 5,366 (-11%) | 0.0 | 16.5 (-46%) |
| Erasure coding, every peer | 618 (-33%) | 1,015 (-23%) | 0.0% | 1,986 (-52%) | 4,951 (-18%) | 0.0 | 12.1 (-61%) |
| Erasure coding, 2 per round | 604 (-35%) | 1,114 (-15%) | 0.0% | 681 (-83%) | 4,529 (-25%) | 0.0 | 5.0 (-84%) |

All nodes.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,005 | 2,965 | 0.0% | 4,197 | 5,298 | 434.2 | 235.4 |
| Plain chunks, 2 per round | 1,109 (+10%) | 2,529 (-15%) | 0.1% | 1,196 (-71%) | 4,750 (-10%) | 98.4 (-77%) | 129.2 (-45%) |
| Erasure coding, every peer | 819 (-19%) | 1,528 (-48%) | 0.0% | 2,075 (-51%) | 4,344 (-18%) | 204.3 (-53%) | 66.5 (-72%) |
| Erasure coding, 2 per round | 750 (-25%) | 1,359 (-54%) | 0.0% | 731 (-83%) | 4,013 (-24%) | 52.4 (-88%) | 28.9 (-88%) |

### Announce and pull (WAP): the announce cap (6 peers per round) and the erasure coding

Change against the first row of a table in brackets. Runs per row: 3, 3, 3, 3.

Small.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 2,853 | 3,187 | 0.0% | 3,653 | 2,934 | 2,409.2 | 1,295.6 |
| Plain chunks, 6 per round | 2,690 (-6%) | 3,045 (-4%) | 0.0% | 2,930 (-20%) | 2,766 (-6%) | 1,515.2 (-37%) | 1,141.7 (-12%) |
| Erasure coding, every peer | 1,452 (-49%) | 1,718 (-46%) | 0.0% | 2,077 (-43%) | 2,416 (-18%) | 1,180.0 (-51%) | 348.0 (-73%) |
| Erasure coding, 6 per round | 1,341 (-53%) | 1,605 (-50%) | 0.1% | 1,635 (-55%) | 2,506 (-15%) | 760.9 (-68%) | 234.0 (-82%) |

Large.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,212 | 1,752 | 0.0% | 5,107 | 4,275 | 485.7 | 130.4 |
| Plain chunks, 6 per round | 1,107 (-9%) | 1,509 (-14%) | 0.0% | 2,696 (-47%) | 4,200 (-2%) | 119.8 (-75%) | 67.6 (-48%) |
| Erasure coding, every peer | 880 (-27%) | 1,133 (-35%) | 0.0% | 2,488 (-51%) | 3,441 (-19%) | 181.8 (-63%) | 38.6 (-70%) |
| Erasure coding, 6 per round | 884 (-27%) | 1,144 (-35%) | 0.1% | 1,469 (-71%) | 3,172 (-26%) | 48.7 (-90%) | 25.8 (-80%) |

Supernode.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 925 | 1,313 | 0.0% | 4,119 | 6,025 | 0.0 | 30.6 |
| Plain chunks, 6 per round | 951 (+3%) | 1,245 (-5%) | 0.0% | 2,169 (-47%) | 5,640 (-6%) | 0.0 | 25.0 (-19%) |
| Erasure coding, every peer | 618 (-33%) | 1,015 (-23%) | 0.0% | 1,986 (-52%) | 4,951 (-18%) | 0.0 | 12.1 (-61%) |
| Erasure coding, 6 per round | 535 (-42%) | 1,049 (-20%) | 0.1% | 1,143 (-72%) | 4,600 (-24%) | 0.0 | 8.1 (-73%) |

All nodes.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,005 | 2,965 | 0.0% | 4,197 | 5,298 | 434.2 | 235.4 |
| Plain chunks, 6 per round | 1,028 (+2%) | 2,795 (-6%) | 0.0% | 2,362 (-44%) | 4,993 (-6%) | 245.2 (-44%) | 198.9 (-15%) |
| Erasure coding, every peer | 819 (-19%) | 1,528 (-48%) | 0.0% | 2,075 (-51%) | 4,344 (-18%) | 204.3 (-53%) | 66.5 (-72%) |
| Erasure coding, 6 per round | 781 (-22%) | 1,423 (-52%) | 0.1% | 1,266 (-70%) | 4,072 (-23%) | 121.4 (-72%) | 44.7 (-81%) |

### Pushes, then pulls: the announce cap (2 peers per round) and the erasure coding

Change against the first row of a table in brackets. Runs per row: 1, 1, 1, 1.

Small.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 3,900 | 4,513 | 2.6% | 5,893 | 3,833 | 807.8 | 807.5 |
| Plain chunks, 2 per round | 4,048 (+4%) | 4,683 (+4%) | 6.1% | 2,244 (-62%) | 3,625 (-5%) | 610.7 (-24%) | 1,023.4 (+27%) |
| Erasure coding, every peer | 1,439 (-63%) | 2,142 (-53%) | 0.2% | 2,973 (-50%) | 3,158 (-18%) | 591.8 (-27%) | 85.8 (-89%) |
| Erasure coding, 2 per round | 1,428 (-63%) | 2,021 (-55%) | 0.0% | 874 (-85%) | 3,161 (-18%) | 552.2 (-32%) | 32.1 (-96%) |

Large.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 1,498 | 1,760 | 0.0% | 3,967 | 4,843 | 232.6 | 143.1 |
| Plain chunks, 2 per round | 1,671 (+12%) | 1,983 (+13%) | 0.0% | 1,271 (-68%) | 5,092 (+5%) | 207.3 (-11%) | 208.6 (+46%) |
| Erasure coding, every peer | 616 (-59%) | 832 (-53%) | 0.2% | 1,793 (-55%) | 4,193 (-13%) | 193.9 (-17%) | 2.6 (-98%) |
| Erasure coding, 2 per round | 600 (-60%) | 841 (-52%) | 0.0% | 459 (-88%) | 4,209 (-13%) | 180.2 (-23%) | 0.5 (-100%) |

Supernode.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 520 | 964 | 0.0% | 2,329 | 7,706 | 0.0 | 2.1 |
| Plain chunks, 2 per round | 651 (+25%) | 1,080 (+12%) | 0.0% | 796 (-66%) | 7,559 (-2%) | 0.0 | 1.1 (-49%) |
| Erasure coding, every peer | 240 (-54%) | 331 (-66%) | 0.2% | 911 (-61%) | 6,218 (-19%) | 0.0 | 0.0 (-99%) |
| Erasure coding, 2 per round | 262 (-50%) | 370 (-62%) | 0.0% | 334 (-86%) | 5,888 (-24%) | 0.0 | 0.0 (-99%) |

All nodes.

| | Held, p50 ms | Held, p95 ms | Not held when the next slot starts | Announcements per slot | Uplink, kB per slot | Uplink packets dropped per slot | Request timeouts per slot |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plain chunks, every peer | 625 | 4,076 | 0.4% | 3,110 | 6,696 | 156.1 | 144.0 |
| Plain chunks, 2 per round | 792 (+27%) | 4,249 (+4%) | 1.0% | 1,085 (-65%) | 6,599 (-1%) | 122.7 (-21%) | 185.5 (+29%) |
| Erasure coding, every peer | 267 (-57%) | 1,611 (-60%) | 0.2% | 1,353 (-56%) | 5,455 (-19%) | 117.9 (-24%) | 13.3 (-91%) |
| Erasure coding, 2 per round | 294 (-53%) | 1,594 (-61%) | 0.0% | 434 (-86%) | 5,227 (-22%) | 109.9 (-30%) | 4.9 (-97%) |

### Run by run

Median time to hold a verified aggregate, ms, by node class.

| Arm | Run | Small | Large | Supernode | All |
|---|---|---:|---:|---:|---:|
| D: Gossipsub | run1 | 1,478 | 536 | 121 | 177 |
| D: Gossipsub | run2 | 1,067 | 509 | 116 | 172 |
| D: Gossipsub | run3 | 1,083 | 488 | 111 | 167 |
| D-p: Gossipsub, every aggregator publishes | run1 | 1,154 | 449 | 109 | 170 |
| A: WAP | run1 | 2,839 | 1,210 | 925 | 1,006 |
| A: WAP | run2 | 2,894 | 1,229 | 930 | 1,011 |
| A: WAP | run3 | 2,826 | 1,194 | 919 | 999 |
| A-a2: WAP, announce to 2 per round | run1 | 2,431 | 1,169 | 1,038 | 1,116 |
| A-a2: WAP, announce to 2 per round | run2 | 2,406 | 1,174 | 1,022 | 1,109 |
| A-a2: WAP, announce to 2 per round | run3 | 2,415 | 1,172 | 1,020 | 1,101 |
| A-a6: WAP, announce to 6 per round | run1 | 2,719 | 1,111 | 951 | 1,027 |
| A-a6: WAP, announce to 6 per round | run2 | 2,710 | 1,117 | 959 | 1,036 |
| A-a6: WAP, announce to 6 per round | run3 | 2,645 | 1,095 | 943 | 1,023 |
| A-p: WAP, every aggregator publishes | run1 | 2,998 | 1,258 | 928 | 1,005 |
| A-w2: WAP, 2 requests per peer | run1 | 2,253 | 1,016 | 841 | 927 |
| A-w4: WAP, 4 requests per peer | run1 | 1,733 | 905 | 734 | 839 |
| A-w64: WAP, 64 requests per peer | run1 | 786 | 385 | 319 | 378 |
| A-w64: WAP, 64 requests per peer | run2 | 831 | 386 | 317 | 381 |
| A-w8: WAP, 8 requests per peer | run1 | 1,221 | 728 | 508 | 677 |
| A-a2-w64: WAP, announce to 2 per round, 64 requests per peer | run1 | 937 | 648 | 565 | 616 |
| A-a6-w2: WAP, announce to 6 per round, 2 requests per peer | run1 | 2,135 | 1,012 | 858 | 941 |
| A-a6-w4: WAP, announce to 6 per round, 4 requests per peer | run1 | 1,588 | 908 | 726 | 845 |
| A-a6-w64: WAP, announce to 6 per round, 64 requests per peer | run1 | 831 | 474 | 388 | 458 |
| A-a6-w8: WAP, announce to 6 per round, 8 requests per peer | run1 | 1,219 | 773 | 540 | 670 |
| A-w64-p: WAP, 64 requests per peer, every aggregator publishes | run1 | 887 | 377 | 312 | 373 |
| B32: WAP + EC | run1 | 1,470 | 871 | 589 | 815 |
| B32: WAP + EC | run2 | 1,457 | 885 | 646 | 828 |
| B32: WAP + EC | run3 | 1,435 | 881 | 611 | 813 |
| B32-a2: WAP + EC, announce to 2 per round | run1 | 1,289 | 895 | 610 | 758 |
| B32-a2: WAP + EC, announce to 2 per round | run2 | 1,293 | 889 | 609 | 752 |
| B32-a2: WAP + EC, announce to 2 per round | run3 | 1,297 | 907 | 595 | 740 |
| B32-a6: WAP + EC, announce to 6 per round | run1 | 1,338 | 878 | 531 | 775 |
| B32-a6: WAP + EC, announce to 6 per round | run2 | 1,334 | 895 | 556 | 806 |
| B32-a6: WAP + EC, announce to 6 per round | run3 | 1,351 | 872 | 516 | 763 |
| B32-p: WAP + EC, every aggregator publishes | run1 | 1,612 | 916 | 683 | 833 |
| B32-s2: WAP + EC, 2 spare requests | run1 | 1,282 | 793 | 404 | 524 |
| B32-s2: WAP + EC, 2 spare requests | run2 | 1,271 | 802 | 377 | 505 |
| B32-w4: WAP + EC, 4 requests per peer | run1 | 792 | 419 | 284 | 365 |
| B32-w4: WAP + EC, 4 requests per peer | run2 | 780 | 411 | 291 | 369 |
| B32-w64: WAP + EC, 64 requests per peer | run1 | 714 | 351 | 302 | 347 |
| B32-w64: WAP + EC, 64 requests per peer | run2 | 727 | 352 | 305 | 346 |
| B32-a2-s2: WAP + EC, announce to 2 per round, 2 spare requests | run1 | 1,252 | 652 | 486 | 584 |
| B32-a2-w64: WAP + EC, announce to 2 per round, 64 requests per peer | run1 | 709 | 495 | 412 | 461 |
| B32-a6-w4: WAP + EC, announce to 6 per round, 4 requests per peer | run1 | 838 | 518 | 369 | 434 |
| B32-w4-p: WAP + EC, 4 requests per peer, every aggregator publishes | run1 | 825 | 410 | 287 | 364 |
| C: Pushes | run1 | 3,900 | 1,498 | 520 | 625 |
| C-a2: Pushes, announce to 2 per round | run1 | 4,048 | 1,671 | 651 | 792 |
| C32: Pushes + EC | run1 | 1,439 | 616 | 240 | 267 |
| C32-a2: Pushes + EC, announce to 2 per round | run1 | 1,428 | 600 | 262 | 294 |

