# EC experiment harness

Measures the dissemination of EIP-8529 aggregate proofs with and without erasure coded proof chunks (`--woof-ec`)
on a local multi-node network under emulated latency, bandwidth, loss and withholding nodes. Results and
limitations are in [REPORT.md](REPORT.md).

## Files

| Path | What it is |
|---|---|
| `Dockerfile` | Experiment image: the `go build` of the root `Dockerfile`, on a Debian base that `ethereum-package@pq` can start. |
| `kurtosis/ethereum-package-kurtosis-1.18.patch` | One-line patch of `ethereum-package@pq` for Kurtosis 1.18.1, which has no `PortSpec(host_ip=...)`. |
| `kurtosis/otel-collector.yaml` | Collector of the `pq` telemetry events of every beacon node, written as JSON lines. |
| `scripts/gen_args.py` | Kurtosis arguments of one arm. Every arm gets the same network. |
| `scripts/net.sh` | Fixed sparse topology, latency, jitter, bandwidth and loss between beacon nodes, by node index. |
| `scripts/run.sh` | One run of one arm: launch, shape, three scenario windows, collection, teardown. |
| `scripts/sweep.sh` | Every arm, several runs each, interleaved. |
| `scripts/analyze.py` | Raw output to CSVs, tables and the figure of the report. |
| `data/` | CSVs, tables and figure of the report. |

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
