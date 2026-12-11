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

