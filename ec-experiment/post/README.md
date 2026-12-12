# WOOF on a model of the PQ devnets

*A local experiment on Prysm, December 2026. A model, not a devnet result.*

**TL;DR.** In this model the biggest win is raising the limit of one request per peer (to 64 here): small nodes
get an aggregate 64% to 72% faster, and erasure coding gets most of that (59% to 72%) with a limit of only 4,
where the announce cap alone gives 3% to 15%. Still to check: a real devnet, with other clients and about 70
peers per node, and how many requests a peer can afford to serve.

**Setup.** 20 nodes on one machine, shaped like the PQ devnets: supernodes, large and small nodes, ten regions,
the same traffic shaper, 16 committees per slot. The baseline is WOOF announce and pull as EIP-8529 had it before
the announce cap: every peer told at once, one request per peer. With it a small node needs 2.9 s to hold a
verified aggregate and a supernode 0.9 s, and the uplink of a small node drops 2,400 packets per slot.

## What each change does

![What each change gives a small node and a supernode](levers.png)

- **The one-request-per-peer rule matters most here.** With `MAX_REQUESTS_PER_PEER` at 8, small nodes are 57%
  faster. At 64 they are 72% faster and their uplinks drop 99% fewer packets, with no announce cap.
- **Erasure coding** (any 32 of the 64 chunks rebuild the proof) makes small nodes 49% faster and supernodes 33%
  faster. With it, 4 requests per peer do about as well as 64 do without it.
- **The announce cap** (`ANNOUNCE_PEERS`) does what it says. Small nodes drop a third fewer packets with the cap
  as written, six peers per round, and three quarters fewer with two of 19 per round, which is close to the
  devnet's six of 70. They get 6% to 15% faster, supernodes 3% to 11% slower.

## Against gossipsub

![Time for a node to hold a verified aggregate of a committee, by node class](by-node-class.png)

Gossipsub is the fastest for supernodes and has the worst tail for small nodes. WOOF with erasure coding and 4
requests per peer (yellow) is within 0.2 s of it for supernodes at the median, and far ahead for small nodes.

## What we would ask for

1. **Reopen `MAX_REQUESTS_PER_PEER`.** The commit that adds the announce cap keeps it at 1. The limit protects the
   node that serves, and that is the side this model does not measure (see the caveats). So we ask for the
   question, not for a value.
2. **Try erasure coding on a devnet.** It needs every client, since it changes the root an aggregator signs. In
   this model it let a small request limit do the work of a large one.
3. **Decide the cap together with the limit.** With 64 requests per peer and plain chunks, a cap of two peers per
   round made every node class slower (one run). The cap as written was not run with a higher limit.

## Caveats

- **The serving side is not measured.** The limit of one request per peer bounds what a node with many peers can
  be asked for at once. Our engine serves every chunk it is asked for, a node has at most 19 peers, and the proofs
  are small. What a higher limit costs a node that serves 70 peers with full-size proofs is open.
- Every node is linked to all 19 others in these figures. On a devnet a node has about 70 peers among 182 nodes.
  A check with 8 peers per node, where two nodes in five are peers of the publisher as on a devnet, gave the same
  order and somewhat smaller gains: 64% for 64 requests per peer, 59% for erasure coding with 4, 42% for erasure
  coding alone, 3% for the cap. One run each.
- Prysm only, on one machine, with padded proofs of 54 kB in place of leanVM proofs. Sizes will differ on a
  devnet, and with 70 peers to ask at once the request limit may bind less. Whether the order of the three changes
  carries is for a devnet to show.
- Runs of 32 slots, one to three per bar. Runs of the same WOOF setup differ by 1% to 6% for small nodes and by up
  to 10% for supernodes.
