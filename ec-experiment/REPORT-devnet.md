# WOOF on a small node: the request limit, erasure coding and the announce cap

Branch `pq-devnet-2-wap-ec`. Short version, written 2026-12-13. "The EIP today" is EIP-8529 as in
ethereum/EIPs#12792 at commit `2d8a596`: an announce cap of 6 and a request limit of 1.

- **Raising the request limit helps small nodes a lot.** The request limit is `MAX_REQUESTS_PER_PEER`: how many
  chunks of a proof a node may ask one peer for at a time. With 4 in place of 1, an aggregate takes 41% less time
  to reach a small node, and the node loses 51% fewer packets.
- **Erasure coding the chunks helps further.** With a request limit of 4 as well: 69% less time, 87% fewer packets.
- **The announce cap is worth keeping.** The announce cap is `ANNOUNCE_PEERS` = 6: how many peers a node tells per
  round which chunks it holds. It changes the wait little (6% less) and removes 37% of the lost packets.

![Wait and lost packets of a small node, by request limit, with and without erasure coding](data/devnet/request-limit.png)

## Setup

- 20 Prysm nodes on one machine, started with Kurtosis, running WOOF in its announce and pull form.
- The connection of each node is slowed down and delayed the way the PQ devnets do it. There are three kinds of
  node: 14 supernodes (1,000 Mbit/s), 3 large nodes (100 Mbit/s down, 50 up) and 3 small nodes (50 Mbit/s down,
  15 up, and 40 ms added to a round trip).
- These speeds are the ones of the devnet operators, from their file
  [traffic_control.yaml](https://github.com/ethpandaops/pq-devnets/blob/master/ansible/inventories/devnet-4/group_vars/all/traffic_control.yaml)
  (lines 7 to 20, read on 2026-12-13). Our copy is `ec-experiment/scripts/net.sh:160`.
- Every node is connected to the other 19. A devnet node has about 70 peers, so the speeds and the size of a proof
  are multiplied by 19 / 70: a small node sends at 4.07 Mbit/s, and a proof is 54,272 bytes.
- A proof here is a stand-in: the signatures themselves, each one verified, padded to that size
  (`beacon-chain/core/pq/proof_padded.go:25`). One machine cannot build real leanVM proofs for 16 committees per
  slot.
- 16 committees per slot. A run measures 32 slots. Each number comes from one to three runs.

## What is measured

- **Wait:** the time from the moment the first aggregator of a committee publishes its aggregate until a small node
  holds the verified aggregate. The tables give the median, in seconds.
- **Packets lost:** the packets the slowed-down uplink of a small node drops because its queue is full, per slot.

## Results

### 1. The request limit (announce cap of 6, no erasure coding)

| Request limit | Wait, seconds | Against the EIP today | Packets lost per slot | Against the EIP today | Runs |
|---|---:|---:|---:|---:|---:|
| 1 (the EIP today) | 2.69 | | 1,515 | | 3 |
| 2 | 2.14 | 21% less | 1,098 | 28% fewer | 1 |
| 4 | 1.59 | 41% less | 747 | 51% fewer | 1 |
| 8 | 1.22 | 55% less | 453 | 70% fewer | 1 |
| 64 | 0.83 | 69% less | 101 | 93% fewer | 1 |

### 2. Erasure coding (announce cap of 6)

The 64 chunks of a proof become a code of which any 32 rebuild it.

| | Wait, seconds | Against the EIP today | Packets lost per slot | Against the EIP today | Runs |
|---|---:|---:|---:|---:|---:|
| Erasure coding, request limit of 1 | 1.34 | 50% less | 761 | 50% fewer | 3 |
| Erasure coding, request limit of 4 | 0.84 | 69% less | 199 | 87% fewer | 1 |

### 3. The announce cap (request limit of 1, no erasure coding)

| | Wait, seconds | Packets lost per slot | Runs |
|---|---:|---:|---:|
| No announce cap: a node tells every peer at once | 2.85 | 2,409 | 3 |
| Announce cap of 6 (the EIP today) | 2.69 (6% less) | 1,515 (37% fewer) | 3 |

### 4. The node that serves (announce cap of 6, one run per request limit)

A higher request limit lets peers ask one node for more chunks at once. To see what that costs a small node, five
runs of 2026-12-13 gave the small nodes enough validators to publish about a quarter of the proofs (90 validators
each, 27% of all).

| Request limit | 1 | 2 | 4 | 8 | 64 |
|---|---:|---:|---:|---:|---:|
| Seconds until the last node holds a proof that a small node published, median | 3.66 | 3.65 | 3.53 | 3.21 | 3.62 |
| Wait of a small node in these runs, seconds | 3.23 | 2.77 | 2.31 | 1.98 | 1.81 |

No cost was measured: a proof of a small node reaches the last node as fast with a request limit of 64 as with 1.
But 19 peers cannot test the serving load of 70 peers. With a request limit of 64, the 70 peers of a small node on
a devnet could each ask it for a whole proof at once: 14 MB, about 7.5 s of its uplink. Here it is 1 MB, about 2 s.

## What this does not show

- **19 peers, not about 70, and Prysm only.** The sizes will differ on a devnet. Only a devnet run can confirm them.
- **One to three runs per number.** Runs of one setup are 1% to 6% apart for small nodes, so a difference of a
  few percent means nothing.
- **Erasure coding is an experiment** behind `--woof-ec`. To be adopted it needs a code fixed in the specification
  (today it is the default matrix of one library, `beacon-chain/core/pq/proof_chunks_coding.go:89`), test
  vectors, and a way to switch a network to it: it changes the root an aggregator signs.

## How to rerun

On AC power, with Docker (a 16 GB Docker VM holds the 20 nodes) and Kurtosis. A run takes about 15 minutes.

```sh
# Once: the Kurtosis package (the four commands at ec-experiment/README.md:118) and the image of this branch.
docker build -f ec-experiment/Dockerfile --target beacon-chain -t prysm-ec-bn:devnet .
docker build -f ec-experiment/Dockerfile --target validator -t prysm-ec-vc:devnet .

# Tables 1 to 3. Compare /tmp/devnet20/summary.md with ec-experiment/data/devnet/summary.md.
export PKG=/tmp/ethereum-package-devnet MODEL=devnet WINDOW=32
export OUT=$PWD/../ec-experiment-out/devnet20
RUNS=3 ec-experiment/scripts/sweep.sh A A-a6 B32-a6
RUNS=1 ec-experiment/scripts/sweep.sh A-a6-w2 A-a6-w4 A-a6-w8 A-a6-w64 B32-a6-w4
python3 ec-experiment/scripts/analyze_devnet.py "$OUT" /tmp/devnet20

# Table 4. Compare the output with ec-experiment/data/devnet-smallpub/by-publisher.txt.
export OUT=$PWD/../ec-experiment-out/devnet20-smallpub
VALIDATORS=50 VALIDATORS_LARGE=8 VALIDATORS_SMALL=90 RUNS=1 ec-experiment/scripts/sweep.sh A-a6 A-a6-w2 A-a6-w4 A-a6-w8 A-a6-w64
python3 ec-experiment/scripts/analyze_devnet.py "$OUT" /tmp/devnet20-smallpub --full
python3 ec-experiment/scripts/by_publisher.py /tmp/devnet20-smallpub
```

`A` in the name of a run is WOOF announce and pull. Its options are read at `ec-experiment/scripts/run.sh:130`.

| What | In the name of a run | Prysm flag | Where in the code |
|---|---|---|---|
| Request limit | `-w4` | `--woof-max-requests-per-peer` (default 1) | Flag `cmd/beacon-chain/flags/base.go:402`, default `beacon-chain/p2p/woof/woof.go:126`, used at `beacon-chain/p2p/woof/dissemination.go:238` |
| Announce cap | `-a6` | `--woof-announce-peers` (default 0: tell every peer at once) | Flag `cmd/beacon-chain/flags/base.go:408`, used at `beacon-chain/p2p/woof/dissemination.go:104` |
| Erasure coding | `B32` in place of `A` | `--woof-ec` and `--woof-ec-data-chunks` (default 32), on every beacon node and validator client | Flags `cmd/flags.go:289` and `cmd/flags.go:295`, coding at `beacon-chain/core/pq/proof_chunks_coding.go:106` |

The earlier long report has every table, among them other transports, an announce cap of 2, a layout with 8 peers
per node and chunk by chunk timings:
https://github.com/satushh/prysm/blob/c13f636a1a5af9239b44ad97b9610b2b4e563c4c/ec-experiment/REPORT-devnet.md.
Its simulator section is not used for the conclusions here.
