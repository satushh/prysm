#!/usr/bin/env bash
# One run of one arm of the EC experiment: launches the network, cuts it down to the fixed topology, shapes it,
# measures the scenario windows back to back, collects the telemetry events, the counters and the logs, and
# removes the network.
#
#   run.sh <arm> <run>
#
# Arms (images are prysm-ec-bn:<tag> and prysm-ec-vc:<tag>, see README.md):
#   A    WAP (announce and pull), no erasure coding          tag wap-ec
#   B32  WAP + erasure coding, 32 data chunks                tag wap-ec
#   B48  WAP + erasure coding, 48 data chunks                tag wap-ec
#   C    WOOF with pushes (pq-devnet-2-waggle profile)       tag waggle
#   C32  WOOF with pushes + erasure coding, 32 data chunks   tag waggle
#   D    gossipsub, whole proof (pq-devnet-2)                tag gossipsub
#   A2   WAP, two requests per peer (control)                tag wap-ec
#   Aw<n>    Arm A with n chunks requested from a peer at a time (default 1), for example Aw64
#   B32w<n>  Arm B32 with n chunks requested from a peer at a time, for example B32w64
#   Cw<n>    Arm C with n chunks requested from a peer at a time
#   C32w<n>  Arm C32 with n chunks requested from a peer at a time
#
# Scenarios, cumulative, WINDOW slots each: latency (latency, jitter and bandwidth), loss (+1% loss),
# withhold (+ the WITHHOLD nodes stop sending the chunks of other nodes). Gossipsub has no withhold scenario.
#
# MODEL=devnet runs the devnet model of PLAN.md instead: N nodes all linked (20 by default), in the classes and
# regions of the PQ devnets and shaped as they are (see net.sh), 16 committees per slot, one window of 40 slots
# without loss. A node has N - 1 peers where a devnet node has about 70, so every load of a node is shrunk by
# SCALE = (N - 1) / 70: the rates and queues of its links, and the size of the proofs. Its arms run one image, tag
# devnet, and are a profile with options:
#   A | B32 | C | C32     WAP or pushes, plain chunks or erasure coding with 32 data chunks
#   D                     gossipsub
#   -a<n>                 announce to n peers per round (--woof-announce-peers), for example A-a6
#   -w<n>                 n chunks requested from a peer at a time, for example B32-a6-w64
#   -s<n>                 with erasure coding, n chunks requested beyond those a node still needs
#                         (--woof-ec-request-surplus), for example B32-s2
#   -p                    every aggregator publishes, covered or not (--pq-debug-publish-covered-aggregates): the
#                         same number of aggregates per slot on every arm, for example B32-p and D-p
#
# Environment:
#   PKG          Patched copy of ethereum-package@pq (see README.md). Required.
#   OUT          Output root (default ec-experiment/out, not committed).
#   N            Beacon nodes (default 10). OFFSETS, FAST_NODES: see net.sh (defaults for 10 nodes).
#   WITHHOLD     Withholding nodes, comma separated (default 4,9: one of the four peers of every other node).
#   WARMUP WINDOW GAP   Slots before the first window, per window, and between windows (default 8, 30, 2).
#   SCENARIOS    Default "latency loss withhold".
#   LOG_LEVEL    Default info.
#   TAG GOSSIP_TAG   With MODEL=devnet, the image tags of the WOOF arms and of arm D (default devnet and
#                gossipsub-devnet).
#   MODEL        star (default) or devnet. With devnet: N (14, 20, 26 or 30: each has its layout below; a node
#                takes up to 570 MB, so a 16 GB Docker VM holds 20), and to override a layout SMALL_NODES,
#                LARGE_NODES, RELAYS (supernodes without validators), SCALE, VALIDATORS, VALIDATORS_LARGE and
#                VALIDATORS_SMALL (1). QUEUE_PKTS (see net.sh), COMMITTEES (default 16), and PROOF_BYTES: the size
#                of the padded proofs that stand for leanVM proofs, which one machine cannot prove and merge for
#                16 committees per slot. Default: DEVNET_PROOF_BYTES (200000) times SCALE. 0 proves with leanVM.
set -euo pipefail

# The script runs from a function, so that bash reads all of it first: editing the file during a run is then harmless.
main() {

ARM=${1:?arm}
RUN=${2:?run}

HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/.." && pwd)
PKG=${PKG:?path of the patched ethereum-package}
OUT_ROOT=${OUT:-$ROOT/out}
export MODEL=${MODEL:-star}
if [ "$MODEL" = devnet ]; then
  # Every node is linked to all the others, and the classes keep the shares of the devnets: 70% supernodes, 16%
  # large, 14% small, spread over the regions. SCALE is the peers of a node over the 70 of a devnet node. Some
  # supernodes only relay, so that a layout has 20 validator clients at most.
  N=${N:-20}
  case "$N" in
    14) offsets="1 2 3 4 5 6 7" small="5 12" large="3 10" relays="" scale=0.1857 validators=90 validators_large=13 ;;
    20) offsets="1 2 3 4 5 6 7 8 9 10" small="5 12 19" large="3 10 17" relays="" scale=0.2714 validators=65 validators_large=8 ;;
    26) offsets="1 2 3 4 5 6 7 8 9 10 11 12 13" small="5 12 19 26" large="3 10 17 24" relays="2 8 14 16 20 22" scale=0.3571 validators=78 validators_large=7 ;;
    30) offsets="1 2 3 4 5 6 7 8 9 10 11 12 13 14 15" small="5 12 19 26" large="3 10 17 24 28" relays="2 6 8 11 14 16 20 22 25 29" scale=0.4143 validators=86 validators_large=6 ;;
    *) echo "no layout of the devnet model for $N nodes: 14, 20, 26 or 30" >&2; exit 1 ;;
  esac
  export OFFSETS=${OFFSETS:-$offsets}
  export SMALL_NODES=${SMALL_NODES:-$small}
  export LARGE_NODES=${LARGE_NODES:-$large}
  RELAYS=${RELAYS-$relays}
  export SCALE=${SCALE:-$scale}
  VALIDATORS=${VALIDATORS:-$validators}
  VALIDATORS_LARGE=${VALIDATORS_LARGE:-$validators_large}
  export QUEUE_PKTS=${QUEUE_PKTS:-1000}
  export NO_JITTER=${NO_JITTER:-0}
  COMMITTEES=${COMMITTEES:-16}
  # A multiple of 64, so that the 64 chunks of a proof are whole.
  PROOF_BYTES=${PROOF_BYTES:-$(awk -v b="${DEVNET_PROOF_BYTES:-200000}" -v s="$SCALE" 'BEGIN { printf "%d", int(b * s / 64) * 64 }')}
  WITHHOLD=${WITHHOLD:-}
  WINDOW=${WINDOW:-40}
  SCENARIOS=${SCENARIOS:-latency}
fi
COMMITTEES=${COMMITTEES:-1}
PROOF_BYTES=${PROOF_BYTES:-0}
VALIDATORS=${VALIDATORS:-64}
N=${N:-10}
export OFFSETS=${OFFSETS:-"1 3"}
export FAST_NODES=${FAST_NODES:-"1 6"}
WITHHOLD=${WITHHOLD-4,9}
WARMUP=${WARMUP:-8}
WINDOW=${WINDOW:-30}
GAP=${GAP:-2}
SCENARIOS=${SCENARIOS:-"latency loss withhold"}
LOG_LEVEL=${LOG_LEVEL:-info}
SLOT_SECONDS=12
# Counters are read, and the network changed, this long into a slot: after the aggregates of the previous slot
# have been disseminated, and before those of the slot are published (60% of the slot).
BOUNDARY_OFFSET=6.5
COLLECTOR_IMAGE=${COLLECTOR_IMAGE:-otel/opentelemetry-collector-contrib:0.114.0}

ec=0 tag=wap-ec
bn_flags=()
if [ "$MODEL" = devnet ]; then
  # A profile, then options separated by dashes.
  tag=${TAG:-devnet}
  IFS=- read -r -a parts <<< "$ARM"
  case "${parts[0]}" in
    A) ;;
    B32) ec=32 ;;
    C) bn_flags+=(--bn-flag=--woof-push-phase=250ms --bn-flag=--woof-request-delay=100ms) ;;
    C32) ec=32; bn_flags+=(--bn-flag=--woof-push-phase=250ms --bn-flag=--woof-request-delay=100ms) ;;
    D) tag=${GOSSIP_TAG:-gossipsub-devnet} ;;
    *) echo "unknown profile ${parts[0]} of arm $ARM" >&2; exit 1 ;;
  esac
  if [ "$PROOF_BYTES" != 0 ]; then bn_flags+=(--bn-flag=--pq-debug-padded-proofs="$PROOF_BYTES"); fi
  for option in "${parts[@]:1}"; do
    case "$option" in
      a[0-9]*) bn_flags+=(--bn-flag=--woof-announce-peers="${option#a}") ;;
      w[0-9]*) bn_flags+=(--bn-flag=--woof-max-requests-per-peer="${option#w}") ;;
      s[0-9]*) bn_flags+=(--bn-flag=--woof-ec-request-surplus="${option#s}") ;;
      p) bn_flags+=(--bn-flag=--pq-debug-publish-covered-aggregates) ;;
      *) echo "unknown option $option of arm $ARM" >&2; exit 1 ;;
    esac
  done
else
case "$ARM" in
  A) ;;
  B32) ec=32 ;;
  B48) ec=48 ;;
  C) tag=waggle ;;
  C32) tag=waggle; ec=32 ;;
  D) tag=gossipsub; SCENARIOS=${SCENARIOS/withhold/}; WITHHOLD="" ;;
  A2) bn_flags+=(--bn-flag=--woof-max-requests-per-peer=2) ;;
  Aw[0-9]*) bn_flags+=(--bn-flag=--woof-max-requests-per-peer="${ARM#Aw}") ;;
  B32w[0-9]*) ec=32; bn_flags+=(--bn-flag=--woof-max-requests-per-peer="${ARM#B32w}") ;;
  Cw[0-9]*) tag=waggle; bn_flags+=(--bn-flag=--woof-max-requests-per-peer="${ARM#Cw}") ;;
  C32w[0-9]*) tag=waggle; ec=32; bn_flags+=(--bn-flag=--woof-max-requests-per-peer="${ARM#C32w}") ;;
  *) echo "unknown arm $ARM" >&2; exit 1 ;;
esac
fi

W1S=$WARMUP;            W1E=$((W1S + WINDOW))
W2S=$((W1E + GAP));     W2E=$((W2S + WINDOW))
W3S=$((W2E + GAP));     W3E=$((W3S + WINDOW))
WITHHOLD_FROM=$((W2E + 1))

arm_lc=$(echo "$ARM" | tr '[:upper:]' '[:lower:]')
ENCLAVE="ec-$arm_lc-$RUN"
OUT="$OUT_ROOT/$ARM/$RUN"
mkdir -p "$OUT/metrics" "$OUT/logs"
# Nothing of an earlier attempt of this run is kept: the collector appends to the telemetry file.
rm -f "$OUT"/telemetry.jsonl "$OUT"/metrics/* "$OUT"/logs/* "$OUT"/health-*.txt "$OUT"/meta.json "$OUT"/run.log \
  "$OUT"/stalls.txt "$OUT"/queue-node*.txt

log() { echo "[$(date -u +%H:%M:%S)] $*" | tee -a "$OUT/run.log"; }

watcher=""
cleanup() {
  if [ -n "$watcher" ]; then kill "$watcher" 2>/dev/null || true; fi
  "$HERE/net.sh" "$ENCLAVE" helpers-stop >/dev/null 2>&1 || true
  docker stop "otel-$ENCLAVE" >/dev/null 2>&1 || true
  docker rm "otel-$ENCLAVE" >/dev/null 2>&1 || true
  if [ "${KEEP:-0}" != 1 ]; then
    kurtosis enclave rm -f "$ENCLAVE" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

# --- launch -----------------------------------------------------------------------------------------------
log "arm $ARM run $RUN: enclave $ENCLAVE, $N nodes, images prysm-ec-{bn,vc}:$tag, scenarios: $SCENARIOS"
kurtosis enclave rm -f "$ENCLAVE" >/dev/null 2>&1 || true
kurtosis enclave add --name "$ENCLAVE" >/dev/null 2>&1

# Kurtosis assigns the addresses of its services itself, from the start of the subnet of the enclave: the
# collector takes the last address, out of its way.
subnet=$(docker network inspect "kt-$ENCLAVE" --format '{{(index .IPAM.Config 0).Subnet}}')
collector_ip=$(python3 -c 'import ipaddress, sys; print(list(ipaddress.ip_network(sys.argv[1]).hosts())[-1])' "$subnet")
docker rm -f "otel-$ENCLAVE" >/dev/null 2>&1 || true
docker run -d --name "otel-$ENCLAVE" --network "kt-$ENCLAVE" --ip "$collector_ip" --user "$(id -u):$(id -g)" \
  -v "$OUT:/out" -v "$ROOT/kurtosis/otel-collector.yaml:/etc/otelcol-contrib/config.yaml:ro" \
  "$COLLECTOR_IMAGE" >/dev/null

withhold_args=()
if [ -n "$WITHHOLD" ]; then
  withhold_args=(--withhold "$WITHHOLD" --withhold-from-slot "$WITHHOLD_FROM")
fi

class_args=()
if [ "$MODEL" = devnet ]; then
  class_args=(--small "${SMALL_NODES// /,}" --large "${LARGE_NODES// /,}" --relays "${RELAYS// /,}"
    --validators-small "${VALIDATORS_SMALL:-1}" --validators-large "${VALIDATORS_LARGE:-8}")
fi

python3 "$HERE/gen_args.py" --nodes "$N" --validators "$VALIDATORS" --committees "$COMMITTEES" \
  ${class_args[@]+"${class_args[@]}"} \
  --bn-image "prysm-ec-bn:$tag" --vc-image "prysm-ec-vc:$tag" \
  --collector "http://$collector_ip:4317" --ec-data-chunks "$ec" --log-level "$LOG_LEVEL" \
  ${bn_flags[@]+"${bn_flags[@]}"} ${withhold_args[@]+"${withhold_args[@]}"} > "$OUT/args.json"

if ! kurtosis run --enclave "$ENCLAVE" "$PKG" --args-file "$OUT/args.json" > "$OUT/kurtosis-run.log" 2>&1; then
  log "kurtosis run failed, see $OUT/kurtosis-run.log"
  exit 1
fi
log "network launched"

containers=()
while IFS= read -r name; do containers+=("$name"); done < <(
  docker ps --filter "network=kt-$ENCLAVE" --format '{{.Names}}' | grep -E '^cl-[0-9]+-' | sort -V
)
[ "${#containers[@]}" -eq "$N" ] || { log "expected $N beacon nodes, found ${#containers[@]}"; exit 1; }

# The ports of a node are read once, by node index from zero: a node that dies later keeps its place, and its
# requests fail on their own.
http_ports=() metrics_ports=()
for c in "${containers[@]}"; do
  http_ports+=("$(docker port "$c" 3500/tcp | head -1 | sed 's/.*://')")
  metrics_ports+=("$(docker port "$c" 8080/tcp | head -1 | sed 's/.*://')")
done

# --- topology and shaping, before the genesis --------------------------------------------------------------
"$HERE/net.sh" "$ENCLAVE" helpers > /dev/null
"$HERE/net.sh" "$ENCLAVE" topology > "$OUT/topology.txt"
"$HERE/net.sh" "$ENCLAVE" shape 0 > "$OUT/shaping.txt"
log "topology and shaping applied"

GENESIS=$(curl -s "localhost:${http_ports[0]}/eth/v1/beacon/genesis" | jq -r '.data.genesis_time')
[ -n "$GENESIS" ] && [ "$GENESIS" != null ] || { log "no genesis time"; exit 1; }
log "genesis at $GENESIS ($(date -u -r "$GENESIS" +%H:%M:%S) UTC)"

# watch_stalls <file>: notes every jump of the clock. A laptop that sleeps, as one on battery does when idle,
# freezes the Docker VM: what a run measured across a jump is void.
watch_stalls() {
  local last now
  last=$(date +%s)
  while sleep 1; do
    now=$(date +%s)
    if [ $((now - last)) -gt 4 ]; then echo "$(date -u +%H:%M:%S) the clock jumped by $((now - last)) s" >> "$1"; fi
    last=$now
  done
}
watch_stalls "$OUT/stalls.txt" &
watcher=$!
disown "$watcher"   # No word from bash when the watcher is stopped.

# sleep_until_boundary <slot>: sleeps until BOUNDARY_OFFSET seconds into the slot.
sleep_until_boundary() {
  python3 -c 'import sys, time; time.sleep(max(0.0, float(sys.argv[1]) + float(sys.argv[2]) * float(sys.argv[3]) + float(sys.argv[4]) - time.time()))' \
    "$GENESIS" "$1" "$SLOT_SECONDS" "$BOUNDARY_OFFSET"
}

# snapshot <label>: the counters of every node, and the shaped bytes of every node.
snapshot() {
  local i
  for i in $(seq 1 "$N"); do
    curl -s --max-time 5 "localhost:${metrics_ports[$((i-1))]}/metrics" \
      | grep -E '^(woof_|pq_proof_chunk_coding|pq_prover_duration|pq_proof_verify_duration|pq_committee_aggregate|p2p_peer_count|process_cpu_seconds_total|telemetry_events)' \
      > "$OUT/metrics/$1-node$i.prom" || true
  done
  "$HERE/net.sh" "$ENCLAVE" counters > "$OUT/metrics/$1-wire.txt"
  log "snapshot $1"
}

# health: the head slot and the peers of every node, and how many of its connections are QUIC and TCP: libp2p picks
# the transport of a connection, and a lost packet stalls every stream of a TCP connection.
health() {
  local i hp line addrs
  for i in $(seq 1 "$N"); do
    hp=${http_ports[$((i-1))]}
    addrs=$(curl -s --max-time 3 "localhost:$hp/eth/v1/node/peers?state=connected" | jq -r '.data[].last_seen_p2p_address' 2>/dev/null || true)
    line="node $i head=$(curl -s --max-time 3 "localhost:$hp/eth/v1/node/syncing" | jq -r '.data.head_slot' 2>/dev/null || echo down) peers=$(curl -s --max-time 3 "localhost:$hp/eth/v1/node/peer_count" | jq -r '.data.connected' 2>/dev/null || echo 0)"
    line="$line quic=$(grep -c quic <<<"$addrs" || true) tcp=$(grep -c '/tcp/' <<<"$addrs" || true)"
    echo "$line" >> "$OUT/health-$1.txt"
  done
  log "health $1: $(awk '{print $3, $4}' "$OUT/health-$1.txt" | sort | uniq -c | tr '\n' ';')"
}

window() { # <scenario> <start slot> <end slot>
  local machine
  sleep_until_boundary "$2"
  snapshot "$1-start"
  if [ "$MODEL" = devnet ]; then
    "$HERE/net.sh" "$ENCLAVE" queues > "$OUT/metrics/$1-start-queues.txt"
    "$HERE/net.sh" "$ENCLAVE" sample > /dev/null
  fi
  sleep_until_boundary "$3"
  snapshot "$1-end"
  if [ "$MODEL" = devnet ]; then
    "$HERE/net.sh" "$ENCLAVE" queues > "$OUT/metrics/$1-end-queues.txt"
    "$HERE/net.sh" "$ENCLAVE" sample-stop "$OUT" > /dev/null
    # The load and the memory of the Docker VM: a window measured while it swaps is not to be trusted.
    machine=$(docker exec "ns-$ENCLAVE-${containers[0]%%--*}" sh -c 'echo load $(cut -d" " -f1-3 /proc/loadavg), MB used and available, swap: $(free -m | awk "NR==2 {print \$3, \$7} NR==3 {print \$3}")' | tr '\n' ' ' || true)
    log "machine: $machine"
  fi
  health "$1"
}

cat > "$OUT/meta.json" <<EOF
{
  "arm": "$ARM", "run": "$RUN", "enclave": "$ENCLAVE", "nodes": $N, "image_tag": "$tag",
  "bn_image_id": "$(docker inspect "prysm-ec-bn:$tag" --format '{{.Id}}')",
  "vc_image_id": "$(docker inspect "prysm-ec-vc:$tag" --format '{{.Id}}')",
  "ec_data_chunks": $ec, "genesis_time": $GENESIS, "slot_seconds": $SLOT_SECONDS,
  "offsets": "$OFFSETS", "fast_nodes": "$FAST_NODES", "withhold": "$WITHHOLD", "withhold_from_slot": $WITHHOLD_FROM,
  "model": "$MODEL", "committees": $COMMITTEES, "small": "${SMALL_NODES:-}", "large": "${LARGE_NODES:-}", "relays": "${RELAYS:-}",
  "scale": ${SCALE:-1}, "queue_pkts": ${QUEUE_PKTS:-0}, "no_jitter": ${NO_JITTER:-0}, "proof_bytes": $PROOF_BYTES, "bn_flags": "${bn_flags[*]+"${bn_flags[*]}"}",
  "scenarios": "$SCENARIOS",
  "windows": {"latency": [$W1S, $W1E], "loss": [$W2S, $W2E], "withhold": [$W3S, $W3E]}
}
EOF

# --- scenario windows ---------------------------------------------------------------------------------------
case " $SCENARIOS " in *" latency "*)
  window latency "$W1S" "$W1E" ;;
esac

case " $SCENARIOS " in *" loss "*)
  sleep_until_boundary "$W1E"
  "$HERE/net.sh" "$ENCLAVE" loss 1 >> "$OUT/shaping.txt"
  log "1% loss applied"
  window loss "$W2S" "$W2E" ;;
esac

case " $SCENARIOS " in *" withhold "*)
  log "nodes $WITHHOLD withhold chunks from slot $WITHHOLD_FROM"
  window withhold "$W3S" "$W3E" ;;
esac

# --- collection ---------------------------------------------------------------------------------------------
kill "$watcher" 2>/dev/null || true
watcher=""
if [ -s "$OUT/stalls.txt" ]; then
  log "the machine stalled during the run, which is void: $(tr '\n' ';' < "$OUT/stalls.txt")"
  exit 1
fi
sleep 8
dead=$(docker ps -a --filter "network=kt-$ENCLAVE" --filter status=exited --format '{{.Names}}' | grep -E '^(cl|vc|el)-' | sed 's/--.*//' | tr '\n' ' ' || true)
if [ -n "$dead" ]; then log "containers that stopped during the run: $dead"; fi
for i in $(seq 1 "$N"); do
  docker logs "${containers[$((i-1))]}" 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | gzip > "$OUT/logs/cl-$i.log.gz" || true
done
docker stop "otel-$ENCLAVE" >/dev/null 2>&1 || true
log "done: $(wc -l < "$OUT/telemetry.jsonl" | tr -d ' ') telemetry batches in $OUT/telemetry.jsonl"
}

main "$@"; exit
