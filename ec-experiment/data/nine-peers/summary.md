### Every arm at a glance

Times in ms as p50 / p95. A slot where no aggregate was published counts as never held. Signers: the mean number of
attestations a published aggregate covers, of the 20 of its committee. Bytes on the aggregate topic: per published
aggregate, summed over the ten nodes, and per node and slot, which also counts how many aggregates a slot needs.
WOOF: chunks, announcements and requests as encoded. Gossipsub: the payloads of the topic, from its traffic telemetry.

| Scenario | Arm | Runs | Node holds a verified aggregate of the slot | Whole proof of an aggregate at a node | Published per slot | Suppressed per slot | Signers per aggregate, of 20 | kB per aggregate on the topic | kB per node and slot on the topic | Request timeouts per aggregate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (i) latency, jitter and bandwidth | B32: WAP + EC, k=32 | 1 | 815 / 932 | 807 / 918 | 1.90 | 2.10 | 20.0 | 1,600 | 304 | 0.0 |
| (i) latency, jitter and bandwidth | B32w64: WAP + EC, k=32, 64 requests per peer | 1 | 511 / 645 | 499 / 634 | 1.17 | 2.83 | 20.0 | 1,598 | 186 | 0.0 |
| (i) latency, jitter and bandwidth | C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 308 / 372 | 299 / 361 | 1.00 | 3.00 | 20.0 | 4,734 | 473 | 0.0 |
| (i) latency, jitter and bandwidth | D: gossipsub, whole proof | 1 | 385 / 502 | 376 / 493 | 1.03 | 2.97 | 20.0 | 11,466 | 1,185 | n/a |
| (ii) + 1% loss | B32: WAP + EC, k=32 | 1 | 1,080 / 1,402 | 1,050 / 1,440 | 2.33 | 1.67 | 20.0 | 1,701 | 397 | 5.4 |
| (ii) + 1% loss | B32w64: WAP + EC, k=32, 64 requests per peer | 1 | 675 / 894 | 680 / 925 | 1.67 | 2.33 | 20.0 | 1,894 | 316 | 2.2 |
| (ii) + 1% loss | C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 546 / 799 | 565 / 816 | 1.33 | 2.67 | 20.0 | 3,330 | 444 | 0.1 |
| (ii) + 1% loss | D: gossipsub, whole proof | 1 | 1,130 / 1,692 | 1,090 / 1,802 | 2.07 | 1.93 | 20.0 | 5,066 | 1,047 | n/a |
| (iii) + 20% withholders | B32: WAP + EC, k=32 | 1 | 1,356 / 2,087 | 1,538 / 2,406 | 2.60 | 1.40 | 20.0 | 1,678 | 436 | 33.1 |
| (iii) + 20% withholders | B32w64: WAP + EC, k=32, 64 requests per peer | 1 | 905 / 1,920 | 1,052 / 2,193 | 2.27 | 1.73 | 20.0 | 1,727 | 391 | 46.8 |
| (iii) + 20% withholders | C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 628 / 1,316 | 684 / 1,749 | 1.70 | 2.30 | 20.0 | 2,562 | 436 | 20.4 |

### Scenario (i) latency, jitter and bandwidth

Per aggregate and node: latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over
(aggregate, receiving node) pairs. Header and whole proof: the pairs where it arrived. Verified: the pairs
whose node verified the proof, which a node skips for an aggregate another one already covers. On gossipsub the
header and the proof arrive together, and a node does not forward an aggregate it holds a covering one for,
so some pairs never get it.

| Arm | Runs | Aggregates | Pairs | Header | Whole proof | Whole proof, p50 of each run | Never got the proof | Verified pairs | Verified | Chunks held when rebuilt, mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 1 | 57 | 513 | 100 / 157 / 168 | 807 / 918 / 973 | 807 | 0 (0.0%) | 244 | 816 / 932 / 1,005 | 32.0 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 1 | 35 | 315 | 92 / 152 / 165 | 499 / 634 / 694 | 499 | 0 (0.0%) | 267 | 512 / 644 / 724 | 32.0 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 30 | 270 | 105 / 159 / 170 | 299 / 361 / 380 | 299 | 0 (0.0%) | 270 | 308 / 372 / 390 | 32.0 |
| D: gossipsub, whole proof | 1 | 31 | 279 | 376 / 493 / 646 | 376 / 493 / 646 | 376 | 0 (0.0%) | 269 | 385 / 500 / 624 | n/a |

The same latency to the whole proof, by the number of hops between the aggregator and the node, as p50 / p95 in ms:

| Arm | 1 hop | 2 hops | 3 hops |
|---|---:|---:|---:|
| B32: WAP + EC, k=32 | 807 / 918 | n/a / n/a | n/a / n/a |
| B32w64: WAP + EC, k=32, 64 requests per peer | 499 / 634 | n/a / n/a | n/a / n/a |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 299 / 361 | n/a / n/a | n/a / n/a |
| D: gossipsub, whole proof | 376 / 493 | n/a / n/a | n/a / n/a |

Per slot (one committee, four aggregators staggered by 600 ms): aggregates published, and the time until a node
that did not publish holds a verified aggregate of the slot, in ms after the first publication of the slot.
This is what the figure plots.

| Arm | Slots | Published per slot, mean | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | Node holds a verified aggregate, p50 / p95 / p99 | p50 of each run | Never | Every node holds one, p50 / p95 | Block applied, s into the slot, p50 / p90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 30 | 1.90 | 0 / 3 / 27 / 0 / 0 | 2.10 | 0.00 | 815 / 932 / 1,005 | 815 | 0 of 243 | 924 / 1,028 | 0.50 / 0.68 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 30 | 1.17 | 0 / 25 / 5 / 0 / 0 | 2.83 | 0.00 | 511 / 645 / 725 | 511 | 0 of 265 | 614 / 738 | 0.53 / 0.78 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 30 | 1.00 | 0 / 30 / 0 / 0 / 0 | 3.00 | 0.00 | 308 / 372 / 390 | 308 | 0 of 270 | 320 / 395 | 0.57 / 0.75 |
| D: gossipsub, whole proof | 30 | 1.03 | 0 / 29 / 1 / 0 / 0 | 2.97 | 0.00 | 385 / 502 / 653 | 385 | 0 of 269 | 443 / 682 | 0.50 / 0.68 |

Bytes per node and per slot: messages on the aggregate topic (WOOF: chunks, announcements and requests as encoded,
gossipsub: the payloads of the topic), and every beacon-to-beacon byte on the wire, all protocols and topics:

| Arm | Sent: chunks | Sent: announcements | Sent: requests | Received: chunks | Sent total, mean (max node) | Wire sent, mean (max node) | Wire received, mean | Request timeouts per slot | RS encode / decode CPU per slot, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 294,348 | 7,584 | 2,067 | 294,348 | 304,000 (385,844) | 2,753,032 (3,008,650) | 2,750,147 | 0.000 | 0.741 / 0.315 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 183,534 | 2,822 | 134 | 183,534 | 186,490 (382,804) | 2,401,259 (3,000,463) | 2,400,911 | 0.000 | 0.505 / 0.206 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 471,282 | 2,024 | 96 | 471,282 | 473,401 (579,345) | 2,730,364 (3,184,358) | 2,729,931 | 0.000 | 0.515 / 0.197 |
| D: gossipsub, whole proof | n/a | n/a | n/a | n/a | 1,184,775 (1,318,776) | 3,770,680 (4,013,614) | 3,772,252 | n/a | n/a / n/a |

Per published aggregate, summed over the ten nodes: bytes on the aggregate topic, chunks a node received
(new before it rebuilt the proof / new after / already held), and request timeouts:

| Arm | Aggregates | kB per aggregate | of which chunks / announcements / requests, kB | Chunks received per node: kept / surplus / duplicate | Request timeouts per aggregate |
|---|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 57 | 1,600 | 1,549 / 39.9 / 10.9 | 28.8 / 0.0 / 0.0 | 0.0 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 35 | 1,598 | 1,573 / 24.2 / 1.2 | 28.8 / 0.1 / 0.3 | 0.0 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 30 | 4,734 | 4,713 / 20.2 / 1.0 | 28.8 / 1.5 / 54.7 | 0.0 |
| D: gossipsub, whole proof | 31 | 11,466 | whole proofs | 70.4 copies of the proof received in all, 9 would be one per other node | n/a |

### Scenario (ii) + 1% loss

Per aggregate and node: latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over
(aggregate, receiving node) pairs. Header and whole proof: the pairs where it arrived. Verified: the pairs
whose node verified the proof, which a node skips for an aggregate another one already covers. On gossipsub the
header and the proof arrive together, and a node does not forward an aggregate it holds a covering one for,
so some pairs never get it.

| Arm | Runs | Aggregates | Pairs | Header | Whole proof | Whole proof, p50 of each run | Never got the proof | Verified pairs | Verified | Chunks held when rebuilt, mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 1 | 70 | 630 | 110 / 330 / 419 | 1,050 / 1,440 / 1,627 | 1,050 | 0 (0.0%) | 230 | 1,080 / 1,395 / 1,535 | 32.0 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 1 | 50 | 450 | 109 / 246 / 416 | 680 / 925 / 1,117 | 680 | 0 (0.0%) | 250 | 674 / 889 / 973 | 32.0 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 40 | 360 | 112 / 183 / 241 | 565 / 816 / 945 | 565 | 0 (0.0%) | 261 | 544 / 795 / 873 | 32.0 |
| D: gossipsub, whole proof | 1 | 62 | 558 | 1,090 / 1,802 / 2,117 | 1,090 / 1,802 / 2,117 | 1,090 | 0 (0.0%) | 241 | 1,024 / 1,639 / 1,813 | n/a |

The same latency to the whole proof, by the number of hops between the aggregator and the node, as p50 / p95 in ms:

| Arm | 1 hop | 2 hops | 3 hops |
|---|---:|---:|---:|
| B32: WAP + EC, k=32 | 1,050 / 1,440 | n/a / n/a | n/a / n/a |
| B32w64: WAP + EC, k=32, 64 requests per peer | 680 / 925 | n/a / n/a | n/a / n/a |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 565 / 816 | n/a / n/a | n/a / n/a |
| D: gossipsub, whole proof | 1,090 / 1,802 | n/a / n/a | n/a / n/a |

Per slot (one committee, four aggregators staggered by 600 ms): aggregates published, and the time until a node
that did not publish holds a verified aggregate of the slot, in ms after the first publication of the slot.
This is what the figure plots.

| Arm | Slots | Published per slot, mean | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | Node holds a verified aggregate, p50 / p95 / p99 | p50 of each run | Never | Every node holds one, p50 / p95 | Block applied, s into the slot, p50 / p90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 30 | 2.33 | 0 / 0 / 20 / 10 / 0 | 1.67 | 0.00 | 1,080 / 1,402 / 1,557 | 1,080 | 0 of 230 | 1,348 / 1,610 | 1.33 / 1.97 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 30 | 1.67 | 0 / 11 / 18 / 1 / 0 | 2.33 | 0.00 | 675 / 894 / 973 | 675 | 0 of 250 | 840 / 995 | 1.35 / 2.01 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 30 | 1.33 | 0 / 20 / 10 / 0 / 0 | 2.67 | 0.00 | 546 / 799 / 957 | 546 | 0 of 260 | 680 / 938 | 1.23 / 1.92 |
| D: gossipsub, whole proof | 30 | 2.07 | 0 / 3 / 22 / 5 / 0 | 1.93 | 0.00 | 1,130 / 1,692 / 1,874 | 1,130 | 0 of 238 | 1,591 / 1,992 | 1.21 / 1.73 |

Bytes per node and per slot: messages on the aggregate topic (WOOF: chunks, announcements and requests as encoded,
gossipsub: the payloads of the topic), and every beacon-to-beacon byte on the wire, all protocols and topics:

| Arm | Sent: chunks | Sent: announcements | Sent: requests | Received: chunks | Sent total, mean (max node) | Wire sent, mean (max node) | Wire received, mean | Request timeouts per slot | RS encode / decode CPU per slot, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 382,133 | 11,968 | 2,797 | 382,133 | 396,897 (537,585) | 2,402,929 (2,785,507) | 2,398,988 | 1.270 | 0.836 / 0.380 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 308,530 | 6,005 | 1,174 | 308,530 | 315,709 (522,442) | 2,199,591 (2,828,736) | 2,200,826 | 0.367 | 0.713 / 0.220 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 438,191 | 4,993 | 818 | 438,191 | 444,002 (524,916) | 2,340,541 (2,767,914) | 2,339,294 | 0.013 | 0.587 / 0.166 |
| D: gossipsub, whole proof | n/a | n/a | n/a | n/a | 1,047,013 (1,193,898) | 3,056,272 (3,421,945) | 3,053,693 | n/a | n/a / n/a |

Per published aggregate, summed over the ten nodes: bytes on the aggregate topic, chunks a node received
(new before it rebuilt the proof / new after / already held), and request timeouts:

| Arm | Aggregates | kB per aggregate | of which chunks / announcements / requests, kB | Chunks received per node: kept / surplus / duplicate | Request timeouts per aggregate |
|---|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 70 | 1,701 | 1,638 / 51.3 / 12.0 | 28.8 / 0.0 / 1.6 | 5.4 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 50 | 1,894 | 1,851 / 36.0 / 7.0 | 28.8 / 0.7 / 5.1 | 2.2 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 40 | 3,330 | 3,286 / 37.4 / 6.1 | 28.8 / 0.7 / 29.4 | 0.1 |
| D: gossipsub, whole proof | 62 | 5,066 | whole proofs | 31.1 copies of the proof received in all, 9 would be one per other node | n/a |

### Scenario (iii) + 20% withholders

Per aggregate and node: latency from the publication of an aggregate, in ms, as p50 / p95 / p99 over
(aggregate, receiving node) pairs. Header and whole proof: the pairs where it arrived. Verified: the pairs
whose node verified the proof, which a node skips for an aggregate another one already covers. On gossipsub the
header and the proof arrive together, and a node does not forward an aggregate it holds a covering one for,
so some pairs never get it.

| Arm | Runs | Aggregates | Pairs | Header | Whole proof | Whole proof, p50 of each run | Never got the proof | Verified pairs | Verified | Chunks held when rebuilt, mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 1 | 78 | 702 | 115 / 286 / 445 | 1,538 / 2,406 / 2,981 | 1,538 | 0 (0.0%) | 227 | 1,325 / 2,006 / 2,341 | 32.0 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 1 | 68 | 612 | 111 / 336 / 447 | 1,052 / 2,193 / 2,837 | 1,052 | 0 (0.0%) | 234 | 886 / 1,774 / 2,190 | 32.0 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 1 | 51 | 459 | 111 / 180 / 235 | 684 / 1,749 / 2,388 | 684 | 0 (0.0%) | 251 | 622 / 1,271 / 1,833 | 32.0 |

The same latency to the whole proof, by the number of hops between the aggregator and the node, as p50 / p95 in ms:

| Arm | 1 hop | 2 hops | 3 hops |
|---|---:|---:|---:|
| B32: WAP + EC, k=32 | 1,538 / 2,406 | n/a / n/a | n/a / n/a |
| B32w64: WAP + EC, k=32, 64 requests per peer | 1,052 / 2,193 | n/a / n/a | n/a / n/a |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 684 / 1,749 | n/a / n/a | n/a / n/a |

Per slot (one committee, four aggregators staggered by 600 ms): aggregates published, and the time until a node
that did not publish holds a verified aggregate of the slot, in ms after the first publication of the slot.
This is what the figure plots.

| Arm | Slots | Published per slot, mean | Slots with 0 / 1 / 2 / 3 / 4 published | Suppressed per slot, mean | Duties missed per slot, mean | Node holds a verified aggregate, p50 / p95 / p99 | p50 of each run | Never | Every node holds one, p50 / p95 | Block applied, s into the slot, p50 / p90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 30 | 2.60 | 0 / 2 / 11 / 14 / 3 | 1.40 | 0.00 | 1,356 / 2,087 / 2,416 | 1,356 | 0 of 222 | 1,966 / 2,490 | 1.56 / 2.16 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 30 | 2.27 | 0 / 3 / 16 / 11 / 0 | 1.73 | 0.00 | 905 / 1,920 / 2,272 | 905 | 0 of 232 | 1,682 / 2,268 | 1.55 / 2.20 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 30 | 1.70 | 0 / 11 / 17 / 2 / 0 | 2.30 | 0.00 | 628 / 1,316 / 2,011 | 628 | 0 of 249 | 868 / 2,070 | 1.44 / 2.04 |

Bytes per node and per slot: messages on the aggregate topic (WOOF: chunks, announcements and requests as encoded,
gossipsub: the payloads of the topic), and every beacon-to-beacon byte on the wire, all protocols and topics:

| Arm | Sent: chunks | Sent: announcements | Sent: requests | Received: chunks | Sent total, mean (max node) | Wire sent, mean (max node) | Wire received, mean | Request timeouts per slot | RS encode / decode CPU per slot, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 417,553 | 15,296 | 3,498 | 417,553 | 436,347 (586,995) | 2,438,243 (2,823,389) | 2,439,563 | 8.600 | 0.987 / 0.473 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 379,857 | 9,677 | 1,881 | 379,857 | 391,415 (685,244) | 2,286,655 (3,047,995) | 2,288,177 | 10.610 | 0.828 / 0.337 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 427,225 | 7,174 | 1,188 | 427,225 | 435,587 (657,670) | 2,346,505 (2,867,903) | 2,348,424 | 3.460 | 0.682 / 0.230 |

Per published aggregate, summed over the ten nodes: bytes on the aggregate topic, chunks a node received
(new before it rebuilt the proof / new after / already held), and request timeouts:

| Arm | Aggregates | kB per aggregate | of which chunks / announcements / requests, kB | Chunks received per node: kept / surplus / duplicate | Request timeouts per aggregate |
|---|---:|---:|---:|---:|---:|
| B32: WAP + EC, k=32 | 78 | 1,678 | 1,606 / 58.8 / 13.5 | 28.8 / 0.0 / 1.0 | 33.1 |
| B32w64: WAP + EC, k=32, 64 requests per peer | 68 | 1,727 | 1,676 / 42.7 / 8.3 | 28.8 / 0.3 / 2.2 | 46.8 |
| C32w64: WOOF with pushes + EC, k=32, 64 requests per peer | 51 | 2,562 | 2,513 / 42.2 / 7.0 | 28.8 / 0.5 / 15.5 | 20.4 |

