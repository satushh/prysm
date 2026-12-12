# EC experiment harness

Measures the dissemination of EIP-8529 aggregate proofs with and without erasure coded proof chunks (`--woof-ec`)
on a local multi-node network under emulated latency, bandwidth, loss and withholding nodes. Results and
limitations are in [REPORT.md](REPORT.md).

## Files

| Path | What it is |
|---|---|
| `Dockerfile` | Experiment image: the `go build` of the root `Dockerfile`, on a Debian base that `ethereum-package@pq` can start. |
| `kurtosis/ethereum-package-kurtosis-1.18.patch` | One-line patch of `ethereum-package@pq` for Kurtosis 1.18.1, which has no `PortSpec(host_ip=...)`. |
| `kurtosis/ethereum-package-committee-size.patch` | Patch of `ethereum-package@pq` for the devnet model: committees of one validator, so that 937 validators fill 16 committees per slot. |
| `kurtosis/otel-collector.yaml` | Collector of the `pq` telemetry events of every beacon node, written as JSON lines. |
| `scripts/gen_args.py` | Kurtosis arguments of one arm. Every arm gets the same network. |
| `scripts/net.sh` | Fixed sparse topology, latency, jitter, bandwidth and loss between beacon nodes, by node index. With `MODEL=devnet`, the classes, regions and shaper of the PQ devnets. |
| `scripts/run.sh` | One run of one arm: launch, shape, three scenario windows, collection, teardown. |
| `scripts/sweep.sh` | Every arm, several runs each, interleaved. |
| `scripts/analyze.py` | Raw output to CSVs, tables and the figure of the report. |
| `scripts/analyze_devnet.py` | Raw output of the devnet model to CSVs and tables, per committee and per node class. |
| `data/` | CSVs, tables and figure of the report. |
| `PLAN.md` | Plan and status of the devnet model: the announce cap of EIP-8529 and erasure coding, each alone and together. |
| `REPORT-devnet.md` | What the devnet model found. |
| `post/` | A two-minute version of it with two figures, and `scripts/levers_figure.py`, which draws its bar chart. |
| `data/devnet*/` | Tables, distributions and figure of that report. |

## Requirements

Docker (the runs here used OrbStack on an Apple M4 Pro, 14 cores, 16 GB VM), Kurtosis 1.18.1, `bash`, `python3`,
`jq`, `curl`, and `uv` for the plots. The helper image `ghcr.io/nicolaka/netshoot` provides `tc` and `ip`, and
`otel/opentelemetry-collector-contrib:0.114.0` collects the telemetry. Kurtosis reads the Docker socket of
`DOCKER_HOST`: with OrbStack, `export DOCKER_HOST=unix://$HOME/.orbstack/run/docker.sock`.

## Reproducing

All commands run from the root of the repository, on branch `pq-devnet-2-wap-ec`.

### 1. The Kurtosis package

```sh
git clone -b pq https://github.com/ethpandaops/ethereum-package.git /tmp/ethereum-package
git -C /tmp/ethereum-package checkout a2ad4ea0558ef2b8912333d8f09b3579c264c205
git -C /tmp/ethereum-package apply "$PWD/ec-experiment/kurtosis/ethereum-package-kurtosis-1.18.patch"
export PKG=/tmp/ethereum-package
```

### 2. The images

Arms A, B32, B48 and A2 run this branch. Arm C runs `pq-devnet-2-waggle` with the commits of this branch on top
(the erasure coding off), so that it differs from arm A by its push profile only. Arm D runs `pq-devnet-2` as it is.

```sh
build() { # <source tree> <tag>
  docker build -f ec-experiment/Dockerfile --target beacon-chain -t "prysm-ec-bn:$2" "$1"
  docker build -f ec-experiment/Dockerfile --target validator -t "prysm-ec-vc:$2" "$1"
}

build . wap-ec

git worktree add -b pq-devnet-2-waggle-ec --no-track ../prysm-pq-devnet-2-waggle-ec origin/pq-devnet-2-waggle
git -C ../prysm-pq-devnet-2-waggle-ec cherry-pick origin/pq-devnet-2-wap..pq-devnet-2-wap-ec
build ../prysm-pq-devnet-2-waggle-ec waggle

git worktree add --detach ../prysm-pq-devnet-2-gossipsub origin/pq-devnet-2
build ../prysm-pq-devnet-2-gossipsub gossipsub
```

### 3. The runs

```sh
export OUT=$PWD/../ec-experiment-out/sweep   # Raw output, 25 to 55 MB per run. Not committed.

# One run of one arm: about 28 minutes (22 for arm D, which has no withholding scenario).
ec-experiment/scripts/run.sh B32 run1

# The sweep of the report: arms A, B32, C and D, three runs each.
ec-experiment/scripts/sweep.sh A B32 C D
```

Other arms: `C32` (pushes with erasure coding), `B48` (48 data chunks) and `A2` (WAP with two requests per peer).
A `w<n>` suffix sets the number of chunks requested from a peer at a time, 1 by default: `Aw64`, `B32w64`, `Cw64`
and `C32w64` lift the limit.

Another topology: `OFFSETS` lists the distances between linked nodes on the ring of ten (`"1 3"` by default, four
peers per node). `OFFSETS="1 2 3 4 5"` links every node to the nine others, as in the sensitivity runs of the report:

```sh
OUT=$PWD/../ec-experiment-out/sweep-deg9 OFFSETS="1 2 3 4 5" FIRST=1 RUNS=1 ec-experiment/scripts/sweep.sh D B32 B32w64 C32w64
uv run --with matplotlib python3 ec-experiment/scripts/analyze.py "$PWD/../ec-experiment-out/sweep-deg9" ec-experiment/data/nine-peers
```

A smoke run with short windows: `WARMUP=6 WINDOW=10 ec-experiment/scripts/run.sh A smoke1`.
`KEEP=1` leaves the network up after a run; remove it with `kurtosis enclave rm -f ec-<arm>-<run>`.

### 4. The analysis

```sh
uv run --with matplotlib python3 ec-experiment/scripts/analyze.py "$OUT" ec-experiment/data --figure
```

The analysis takes every run folder that holds a `meta.json` and a `telemetry.jsonl`. A run in progress holds
both: let it finish first, or point the analysis at a folder of links to the finished arms.

## The devnet model

A second testbed, for the problem of the PQ devnets: uplink congestion on small nodes. [PLAN.md](PLAN.md) says what
it models and why, and [REPORT-devnet.md](REPORT-devnet.md) what it found. In short: 20 nodes all linked, 14 supernodes, 3 large and 3 small, in the ten regions of the
devnets and behind the shaper the devnets use, 16 committees per slot, padded proofs in place of leanVM proofs, and
every load of a node shrunk by 19 / 70, the ratio of the peers of a node here and there.

Run the sweeps of this model on AC power. A laptop on battery sleeps when idle, which freezes the Docker VM:
`scripts/run.sh` voids a run across such a stall, and `scripts/sweep.sh` waits for AC power.

The package needs both patches, and the arms two images: this branch for every WOOF arm, and `pq-devnet-2` with the
padded proofs for gossipsub.

```sh
git clone -b pq https://github.com/ethpandaops/ethereum-package.git /tmp/ethereum-package-devnet
git -C /tmp/ethereum-package-devnet checkout a2ad4ea0558ef2b8912333d8f09b3579c264c205
git -C /tmp/ethereum-package-devnet apply "$PWD/ec-experiment/kurtosis/ethereum-package-kurtosis-1.18.patch"
git -C /tmp/ethereum-package-devnet apply "$PWD/ec-experiment/kurtosis/ethereum-package-committee-size.patch"

build . devnet
git worktree add -b pq-devnet-2-padded --no-track ../prysm-pq-devnet-2-padded origin/pq-devnet-2
# The padded proofs. Two conflicts: in beacon-chain/core/pq/BUILD.bazel keep the side of pq-devnet-2 and add
# proof_padded.go and proof_padded_test.go, and drop the changelog fragment of this branch.
git -C ../prysm-pq-devnet-2-padded cherry-pick 4c96bcf40b
build ../prysm-pq-devnet-2-padded gossipsub-devnet
```

An arm is a profile and options: `A` (WAP), `B32` (WAP with erasure coding), `C` (pushes), `C32` (pushes with
erasure coding) or `D` (gossipsub), then:

| Option | What it sets |
|---|---|
| `-a<n>` | Announce to n peers per round (`--woof-announce-peers`). `A-a6` is WAP with the announce cap of the EIP |
| `-w<n>` | Request n chunks from a peer at a time, not one (`--woof-max-requests-per-peer`) |
| `-s<n>` | With erasure coding, request n chunks more than still needed (`--woof-ec-request-surplus`) |
| `-p` | Every aggregator publishes, covered or not (`--pq-debug-publish-covered-aggregates`) |

```sh
export PKG=/tmp/ethereum-package-devnet MODEL=devnet
export OUT=$PWD/../ec-experiment-out/devnet

# One run: about 15 minutes, one window of 40 slots.
ec-experiment/scripts/run.sh A-a6 run1

# The two by two of the announce cap and the erasure coding, on WAP.
RUNS=3 ec-experiment/scripts/sweep.sh A A-a2 B32 B32-a2

python3 ec-experiment/scripts/analyze_devnet.py "$OUT" ec-experiment/data/devnet
```

`N` picks the layout: 14 or 20 nodes (the default), each at its own `SCALE`, the peers of a node over 70.
`OFFSETS="1 4 6 9"` links each of 20 nodes to 8 others, two hops apart at most, in place of all 19. The
layouts of 26 and 30 nodes need a Docker VM of 20 and 24 GB: a node takes up to 570 MB. `SCALE` multiplies the rates, bursts and queues of the links and, unless
`PROOF_BYTES` is set, the 200,000 bytes of a proof. `COMMITTEES` (16), `SMALL_NODES`, `LARGE_NODES`, `RELAYS` and
`QUEUE_PKTS` are in the headers of `scripts/run.sh` and `scripts/net.sh`. `NO_JITTER=1` shapes without the jitter
of the node classes, and `QUEUE_PKTS=10000` with a queue ten times as long. The log of a run ends its window with
the load and the memory of the Docker VM: a window measured while the VM swaps is not to be trusted.

The analysis takes the finished runs of a folder, those whose `run.log` ends with `done:`. `--full` also writes
the rows behind the tables, which are large, and `--figure` draws the figure.

## What a run does

1. Starts a telemetry collector on the enclave network, then 10 Prysm beacon nodes with geth and a validator
   client each (640 validators, PQ at genesis, mainnet preset, 12 s slots, one committee per slot with four
   aggregators staggered by 600 ms).
2. Cuts the beacon-to-beacon links down to a fixed graph where every node has four peers (`net.sh topology`),
   and shapes what is left (`net.sh shape`): a one-way delay of 50 to 150 ms per node with 10% jitter, 50 Mbit/s
   up and 100 Mbit/s down, two nodes at 1 Gbit/s. Beacon-to-execution and validator traffic is not shaped.
3. Measures three windows of 30 slots back to back: latency and bandwidth only, then with 1% loss, then with
   nodes 4 and 9 withholding the chunks of other nodes (`--woof-debug-withhold-chunks`, from a set slot).
   Counters are read 6.5 s into the first slot of a window and of the slot after its last. After each window the
   head, the peers and the transports of the connections of every node go to `health-<scenario>.txt`.
4. Saves the telemetry events, the counters, the shaped bytes of every node and the beacon node logs, and removes
   the network.
