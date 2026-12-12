# WOOF on a model of the PQ devnets: the request limit, erasure coding and the announce cap

*A local experiment on Prysm, 2026-12-12. It is not a devnet result. It is a model of one, to say which changes to
EIP-8529 look worth a devnet's time.*

## The short version

- We built a 20-node model of the PQ devnets on one machine: the three node classes, the ten regions, the shaper
  the devnets use, 16 committees per slot. It shows the small-node problem. With WOOF announce and pull as
  specified, a small node needs 2.9 s to hold a verified aggregate where a supernode needs 0.9 s, and the queue of
  its uplink drops 2,400 packets per slot, nearly all in the two seconds after the aggregates are published.
- **The announce cap** (`ANNOUNCE_PEERS`, commit `2d8a596` of ethereum/EIPs#12792) does what it says: a third to
  three quarters fewer packets dropped on the uplinks of small nodes. Small nodes get 6% to 15% faster, supernodes
  3% to 11% slower.
- **Erasure coding**, where any 32 of the 64 chunks rebuild the proof, makes small nodes 49% faster and supernodes
  33% faster. On the push profile it is 63% and 54%.
- **`MAX_REQUESTS_PER_PEER` = 1 moved more than either.** With 8 requests per peer small nodes were 57% faster.
  With 64 they were 72% faster and their uplinks stopped dropping packets, with no cap at all. Erasure coding
  with 4 requests per peer did as well as plain chunks with 64.

![What each change gives a small node and a supernode](levers.png)

## What we would ask for

1. **Reopen `MAX_REQUESTS_PER_PEER`.** The commit that adds the cap also settles that a node requests one chunk
   per peer at a time. In this model, and in an earlier one with four peers per node, that rule costs more than
   anything else we measured. No message has to change: a request already carries one bit per chunk. What has to
   be decided is how many chunks a peer must serve at once, and the model cannot pick that number.
2. **Try erasure coding on a devnet.** It needs every client, since it changes the root an aggregator signs. What
   it buys is that a small request limit is enough, which is what the limit is there for: a bound on what one peer
   has to serve.
3. **Judge the cap together with the limit.** With one request per peer the cap helps small nodes a little. With
   64 requests per peer and plain chunks it made every class slower, supernodes by 78%.

## A reading of why

A supernode holds 56 of the 64 chunks of a proof after 0.48 s, and the last one after 0.93 s. Those last chunks
are not rare: nearly every other node already holds them. What the node waits for is its own outstanding
requests, one per peer, each held until it is served or times out after half a second, and some of them sit at a
congested small node. Needing only 32 chunks, or asking a peer for several at once, cuts that wait. Pulling one
chunk per round trip also means one request per chunk and something new to announce after almost every chunk,
which is where much of the burst on the uplink of a small node seems to come from. The telemetry records when a
chunk arrived, not which request brought it, so this is a reading that fits the data, not a proof.

## The numbers

Seconds for a node to hold a verified aggregate of a committee after its first aggregator published, median /
95th percentile, by node class.

|  | Runs | Small nodes | Large nodes | Supernodes | All nodes | Packets a small node's uplink drops per slot |
|---|---:|---:|---:|---:|---:|---:|
| WAP, plain chunks, every peer told at once (`A`) | 3 | 2.85 / 3.19 | 1.21 / 1.75 | 0.93 / 1.31 | 1.00 / 2.97 | 2,409 |
| WAP, plain chunks, cap of 6 (`A-a6`) | 3 | 2.69 / 3.04 | 1.11 / 1.51 | 0.95 / 1.24 | 1.03 / 2.79 | 1,515 |
| WAP, plain chunks, cap of 2 (`A-a2`) | 3 | 2.42 / 2.77 | 1.17 / 1.54 | 1.03 / 1.38 | 1.11 / 2.53 | 643 |
| WAP, erasure coding, every peer told at once (`B32`) | 3 | 1.45 / 1.72 | 0.88 / 1.13 | 0.62 / 1.02 | 0.82 / 1.53 | 1,180 |
| WAP, erasure coding, cap of 2 (`B32-a2`) | 3 | 1.29 / 1.51 | 0.90 / 1.22 | 0.60 / 1.11 | 0.75 / 1.36 | 331 |
| Plain chunks, 4 requests per peer (`A-w4`) | 1 | 1.73 / 2.43 | 0.90 / 1.30 | 0.73 / 1.04 | 0.84 / 1.92 | 1,159 |
| Plain chunks, 8 requests per peer (`A-w8`) | 1 | 1.22 / 1.76 | 0.73 / 1.03 | 0.51 / 0.96 | 0.68 / 1.40 | 612 |
| Plain chunks, 64 requests per peer (`A-w64`) | 2 | 0.81 / 1.29 | 0.39 / 0.81 | 0.32 / 0.70 | 0.38 / 0.97 | 33 |
| Erasure coding, 4 requests per peer (`B32-w4`) | 2 | 0.79 / 1.05 | 0.41 / 0.78 | 0.29 / 0.51 | 0.37 / 0.87 | 88 |
| Erasure coding, 2 spare requests (`B32-s2`) | 2 | 1.28 / 1.53 | 0.80 / 0.98 | 0.39 / 0.84 | 0.52 / 1.35 | 962 |
| Gossipsub (`D`) | 3 | 1.21 / 4.82 | 0.51 / 1.68 | 0.12 / 0.35 | 0.17 / 2.28 | 118 |

![Time for a node to hold a verified aggregate of a committee, by node class](by-node-class.png)

Gossipsub, the baseline of devnet-2, is the fastest for supernodes and has the worst tail for small nodes: it
keeps their uplink 87% used, and 6.7% of their aggregates are not there when the next slot starts.

## What the model is

- 20 Prysm nodes, each with geth and a validator client: 14 supernodes, 3 large and 3 small nodes, in the shares
  of the devnets, placed in their ten regions.
- Shaped as Brakebear shapes a devnet host: per direction a rate limit over one queue counted in packets, with the
  added latency and jitter of the class.
- A node has 19 peers here and about 70 on a devnet, so link rates, queues and proofs are all multiplied by
  19 / 70. Proofs are padded signatures of 54 kB in place of leanVM proofs of 200 kB.
- 16 committees per slot, 937 validators. Three runs of 32 slots for the main arms, one or two for the others.
  Runs of an arm differ by 1% to 6%.

## What it cannot say

- **Every node is linked to every other.** On a devnet two nodes in five are peers of the node that published an
  aggregate. Here all are, so with a large request limit every node can take the whole proof from the publisher.
  How much of the 72% that explains is not measured yet. The earlier experiment had four peers per node and
  several hops, and lifting the limit took the median from 2.9 s to 0.7 s there too.
- **Sizes will differ on a devnet.** 19 peers are not 70, a proof here fits fewer packets, committees have two
  validators, and proving costs no CPU. The order of the three changes is what we would expect to carry.
- **One client.** Prysm only, on one machine.
- **A large limit has a price the model shows only mildly**: every peer can ask the publisher for everything. An
  aggregate published by a large node spread in 0.78 s with 64 requests per peer, against 0.36 s for one published
  by a supernode. With 70 peers and proofs at full size a small publisher would have 14 MB to send at once.

The report with every table, the data and the code are on a branch we can share.
