#!/usr/bin/env bash
# Network emulation between the beacon nodes of a Kurtosis enclave: a fixed sparse topology, and per-node
# latency, jitter, bandwidth and loss. Everything is a function of the node index, so every arm and run gets
# the same network.
#
#   net.sh <enclave> topology        Cut every beacon-to-beacon link that is not in the topology.
#   net.sh <enclave> shape [loss%]   Shape the beacon-to-beacon traffic of every node (default: no loss).
#   net.sh <enclave> loss <loss%>    Change the loss of an already shaped network, in place.
#   net.sh <enclave> clear           Remove the shaping (the topology stays).
#   net.sh <enclave> counters        Print "node tx_bytes rx_bytes": the shaped beacon-to-beacon bytes of every node.
#   net.sh <enclave> show            Print the parameters and the qdiscs of every node.
#
#   net.sh <enclave> queues          Print the uplink and downlink queues of every node: sent, drops, backlog.
#   net.sh <enclave> sample          Start sampling the queues of the small and large nodes, four times a second.
#   net.sh <enclave> sample-stop <dir>   Stop it, and write the samples to <dir>/queue-node<i>.txt.
#   net.sh <enclave> helpers         Start one helper container per node, which the other commands then run in:
#                                    much faster than a container per command. helpers-stop removes them.
#
# Only traffic between beacon nodes is touched. Beacon-to-execution and validator-to-beacon traffic is left
# alone: delaying it makes validators miss their duties, which is not what is measured here.
#
# Topology: node i is linked to nodes i +- OFFSETS (mod N), a circulant graph. With 12 nodes and "1 5" every
# node has 4 peers and the diameter is 3. Links are cut with unreachable routes in both nodes.
# Shaping, per node: egress delay 50 + (37 i mod 101) ms with 10% jitter (no reordering), so one-way latencies
# are 50 to 150 ms and round trips 100 to 300 ms; 50 Mbit/s up and 100 Mbit/s down, except FAST_NODES at 1 Gbit/s.
#
# MODEL=devnet shapes as the PQ devnets do instead (see PLAN.md). The devnets shape with Brakebear
# (ethpandaops/brakebear, internal/uplink/render.go), which this mirrors:
#   - Classes: SMALL_NODES at 50 / 15 Mbit/s down / up with 40 +- 10 ms added to the round trip, LARGE_NODES at
#     100 / 50 Mbit/s with 15 +- 5 ms, the others supernodes at 1 Gbit/s without added latency.
#   - Each direction of a node is an HTB class at its rate, with a burst of 131072 bytes, over one netem queue of
#     QUEUE_PKTS (1000) packets that adds half the latency and half the jitter. netem delays every packet on its
#     own, so the jitter reorders packets, as on the devnets. A supernode has fq_codel instead of netem.
#   - Between the uplink of the sender and the downlink of the receiver, a pair is half the round trip of their
#     regions apart: node i is in region i of the ten regions of the devnet, in turn.
#   - SCALE multiplies the rates, the bursts and the queue lengths: the devnet shrunk in every load, not in time.
#   - Two switches tell what the shaper itself does to a node: NO_JITTER=1 drops the jitter, and with it the
#     reordering, and QUEUE_PKTS sets another queue length.
# A packet from node j to node i crosses three stages: in j an IFB device at the egress of eth0 (the uplink of j)
# and then the root of eth0 (the path to i), and in i an IFB device at the ingress of eth0 (the downlink of i).
# The delays are exact while the nodes run. In an idle Docker VM its timers fire late, by up to 10 ms.
set -euo pipefail

# The script runs from a function, so that bash reads all of it first: editing the file during a run is then harmless.
main() {

ENCLAVE=${1:?enclave}
CMD=${2:?topology|shape|loss|clear|counters|queues|sample|sample-stop|helpers|helpers-stop|show}
ARG=${3:-0}

OFFSETS=${OFFSETS:-"1 5"}
FAST_NODES=${FAST_NODES:-"1 7"}
UP_MBIT=${UP_MBIT:-50}
DOWN_MBIT=${DOWN_MBIT:-100}
FAST_MBIT=${FAST_MBIT:-1000}
HELPER=${HELPER:-ghcr.io/nicolaka/netshoot:latest}
MODEL=${MODEL:-star}
SMALL_NODES=${SMALL_NODES:-}
LARGE_NODES=${LARGE_NODES:-}
SCALE=${SCALE:-1}
QUEUE_PKTS=${QUEUE_PKTS:-1000}
NO_JITTER=${NO_JITTER:-0}

# The beacon node of index i is the container cl-<i>-..., running or not: a node that died keeps its index.
containers=()
while IFS= read -r name; do containers+=("$name"); done < <(
  docker ps -a --filter "network=kt-$ENCLAVE" --format '{{.Names}}' | grep -E '^cl-[0-9]+-' | sort -V
)
N=${#containers[@]}
[ "$N" -gt 0 ] || { echo "no beacon node in enclave $ENCLAVE" >&2; exit 1; }

ips=()
for c in "${containers[@]}"; do
  ips+=("$(docker inspect "$c" --format "{{(index .NetworkSettings.Networks \"kt-$ENCLAVE\").IPAddress}}")")
done

# helper_of <container>: name of the helper container of a beacon node.
helper_of() { echo "ns-$ENCLAVE-${1%%--*}"; }
USE_HELPERS=0
if [ -n "$(docker ps -q --filter "name=^$(helper_of "${containers[0]}")\$")" ]; then USE_HELPERS=1; fi

# in_netns <container> <script>: runs a shell script in the network namespace of a container, in its helper if
# the helpers are up.
in_netns() {
  if [ "$USE_HELPERS" = 1 ]; then
    docker exec "$(helper_of "$1")" sh -c "$2"
    return
  fi
  docker run --rm --privileged --network "container:$1" "$HELPER" sh -c "$2"
}

# linked <i> <j>: whether nodes i and j (1-based) are linked.
linked() {
  local d=$(( ($1 - $2 + N) % N )) o
  for o in $OFFSETS; do
    if [ "$d" -eq $(( o % N )) ] || [ "$d" -eq $(( (N - o) % N )) ]; then return 0; fi
  done
  return 1
}

delay_ms() { echo $(( 50 + ($1 * 37) % 101 )); }

rate_mbit() { # <i> <up|down>
  local f
  for f in $FAST_NODES; do [ "$f" -eq "$1" ] && { echo "$FAST_MBIT"; return; }; done
  [ "$2" = up ] && echo "$UP_MBIT" || echo "$DOWN_MBIT"
}

netem_args() { # <i> <loss%>
  local d; d=$(delay_ms "$1")
  local args="delay ${d}ms $(( d / 10 ))ms distribution normal limit 100000"
  if [ "$2" != 0 ]; then args="$args loss ${2}%"; fi
  echo "$args"
}

# --- the devnet model ----------------------------------------------------------------------------------------

# Regions of the devnet hosts, in the order of its terraform. Node i is in region (i - 1) mod 10.
REGIONS="nyc1 sgp1 lon1 nyc3 ams3 fra1 tor1 blr1 sfo3 syd1"

region_of() { # <i>
  # shellcheck disable=SC2086
  set -- $1 $REGIONS
  local i=$1; shift
  eval "echo \${$(( (i - 1) % 10 + 1 ))}"
}

# rtt_ms <region> <region>: round trip between two regions in ms. Public figures, rounded: to be replaced by
# measured ones. The two New York regions are 1 ms apart.
rtt_ms() {
  local a=${1%[0-9]} b=${2%[0-9]} k
  if [ "$a" = "$b" ]; then echo 1; return; fi
  if [ "$a" \< "$b" ]; then k="$a-$b"; else k="$b-$a"; fi
  case "$k" in
    ams-blr) echo 130 ;; ams-fra) echo 7 ;;   ams-lon) echo 8 ;;   ams-nyc) echo 78 ;;  ams-sfo) echo 142 ;;
    ams-sgp) echo 164 ;; ams-syd) echo 256 ;; ams-tor) echo 90 ;;
    blr-fra) echo 124 ;; blr-lon) echo 133 ;; blr-nyc) echo 205 ;; blr-sfo) echo 232 ;; blr-sgp) echo 36 ;;
    blr-syd) echo 128 ;; blr-tor) echo 217 ;;
    fra-lon) echo 13 ;;  fra-nyc) echo 84 ;;  fra-sfo) echo 148 ;; fra-sgp) echo 158 ;; fra-syd) echo 250 ;;
    fra-tor) echo 96 ;;
    lon-nyc) echo 72 ;;  lon-sfo) echo 136 ;; lon-sgp) echo 172 ;; lon-syd) echo 262 ;; lon-tor) echo 84 ;;
    nyc-sfo) echo 70 ;;  nyc-sgp) echo 232 ;; nyc-syd) echo 204 ;; nyc-tor) echo 12 ;;
    sfo-sgp) echo 172 ;; sfo-syd) echo 142 ;; sfo-tor) echo 62 ;;
    sgp-syd) echo 92 ;;  sgp-tor) echo 225 ;;
    syd-tor) echo 210 ;;
    *) echo "no round trip for $k" >&2; exit 1 ;;
  esac
}

class_of() { # <i>
  local n
  for n in $SMALL_NODES; do [ "$n" -eq "$1" ] && { echo small; return; }; done
  for n in $LARGE_NODES; do [ "$n" -eq "$1" ] && { echo large; return; }; done
  echo super
}

# class_param <class> <up|down|latency|jitter>: Mbit/s of the devnet before SCALE, or ms added to the round trip.
class_param() {
  case "$1-$2" in
    small-up) echo 15 ;;   small-down) echo 50 ;;   small-latency) echo 40 ;; small-jitter) echo 10 ;;
    large-up) echo 50 ;;   large-down) echo 100 ;;  large-latency) echo 15 ;; large-jitter) echo 5 ;;
    super-up) echo 1000 ;; super-down) echo 1000 ;; super-latency) echo 0 ;;  super-jitter) echo 0 ;;
  esac
}

# rate_kbit <i> <up|down>: the scaled rate of node i.
rate_kbit() {
  awk -v m="$(class_param "$(class_of "$1")" "$2")" -v s="$SCALE" 'BEGIN { printf "%d", m * 1000 * s }'
}

# burst_bytes <kbit>: the burst of Brakebear, 131072 bytes times SCALE, or 1 ms at the rate if that is more.
burst_bytes() { awk -v r="$1" -v s="$SCALE" 'BEGIN { b = int(131072 * s); m = int(r / 8); if (b < m) b = m; if (b < 3028) b = 3028; print b }'; }

# queue_pkts: the netem queue of Brakebear, QUEUE_PKTS packets, times SCALE.
queue_pkts() { awk -v q="$QUEUE_PKTS" -v s="$SCALE" 'BEGIN { p = int(q * s + 0.5); if (p < 10) p = 10; print p }'; }

# leaf_qdisc <i>: the queue of one direction of node i: netem with half the added latency and half the jitter of
# its class, as Brakebear splits them, or fq_codel for a class without latency.
leaf_qdisc() {
  local cls lat jit
  cls=$(class_of "$1")
  lat=$(class_param "$cls" latency)
  jit=$(class_param "$cls" jitter)
  if [ "$lat" = 0 ]; then echo "fq_codel"; return; fi
  if [ "$NO_JITTER" = 1 ]; then echo "netem limit $(queue_pkts) delay $(( lat * 500 ))us"; return; fi
  echo "netem limit $(queue_pkts) delay $(( lat * 500 ))us $(( jit * 500 ))us"
}

# path_netem <j> <i> <loss%>: netem arguments for the path from node j to node i: half the round trip of their
# regions, without jitter.
path_netem() {
  local args
  args="delay $(( $(rtt_ms "$(region_of "$1")" "$(region_of "$2")") * 500 ))us limit 100000"
  if [ "$3" != 0 ]; then args="$args loss ${3}%"; fi
  echo "$args"
}

# shape_devnet <loss%>: the three stages of the header. Only the traffic between beacon nodes is redirected to the
# IFB devices, so their default class takes all of it. Packets that leave ifb1 go on to the root of eth0, whose
# classes do not limit the rate: one per peer, for the delay of the path.
shape_devnet() {
  local i j up down ub db h paths
  for i in $(seq 1 "$N"); do
    up=$(rate_kbit "$i" up) down=$(rate_kbit "$i" down)
    ub=$(burst_bytes "$up") db=$(burst_bytes "$down")
    paths=""
    for j in $(seq 1 "$N"); do
      [ "$i" -eq "$j" ] && continue
      h=$(printf '%x' $((256 + j)))
      paths="$paths
        tc filter add dev eth0 egress protocol ip prio 1 u32 match ip dst ${ips[$((j-1))]}/32 action mirred egress redirect dev ifb1;
        tc filter add dev eth0 ingress protocol ip prio 1 u32 match ip src ${ips[$((j-1))]}/32 action mirred egress redirect dev ifb0;
        tc class add dev eth0 parent 1: classid 1:$h htb rate 10gbit ceil 10gbit burst 1250000 cburst 1250000 quantum 60000;
        tc qdisc add dev eth0 parent 1:$h handle $h: netem $(path_netem "$i" "$j" "$1");
        tc filter add dev eth0 protocol ip parent 1: prio 1 u32 match ip dst ${ips[$((j-1))]}/32 flowid 1:$h;"
    done
    in_netns "${containers[$((i-1))]}" "
      set -e
      tc qdisc del dev eth0 root 2>/dev/null || true
      tc qdisc del dev eth0 clsact 2>/dev/null || true
      tc qdisc del dev eth0 ingress 2>/dev/null || true
      ip link del ifb0 2>/dev/null || true
      ip link del ifb1 2>/dev/null || true
      ip link add ifb0 type ifb
      ip link add ifb1 type ifb
      ip link set ifb0 up
      ip link set ifb1 up
      tc qdisc add dev ifb1 root handle 1: htb default 20
      tc class add dev ifb1 parent 1: classid 1:20 htb rate ${up}kbit ceil ${up}kbit burst $ub cburst $ub
      tc qdisc add dev ifb1 parent 1:20 handle 20: $(leaf_qdisc "$i")
      tc qdisc add dev ifb0 root handle 1: htb default 20
      tc class add dev ifb0 parent 1: classid 1:20 htb rate ${down}kbit ceil ${down}kbit burst $db cburst $db
      tc qdisc add dev ifb0 parent 1:20 handle 20: $(leaf_qdisc "$i")
      tc qdisc add dev eth0 root handle 1: htb default 0
      tc qdisc add dev eth0 clsact
      $paths
    "
    echo "node $i: $(class_of "$i") in $(region_of "$i"), up ${up}kbit burst $ub, down ${down}kbit burst $db, each over: $(leaf_qdisc "$i"), loss ${1}%"
  done
}

case "$CMD" in
topology)
  for i in $(seq 1 "$N"); do
    script="" peers=""
    for j in $(seq 1 "$N"); do
      [ "$i" -eq "$j" ] && continue
      if linked "$i" "$j"; then peers="$peers $j"; else script="$script ip route replace unreachable ${ips[$((j-1))]}/32;"; fi
    done
    in_netns "${containers[$((i-1))]}" "$script"
    echo "node $i (${ips[$((i-1))]}): peers$peers"
  done
  ;;

shape)
  if [ "$MODEL" = devnet ]; then shape_devnet "$ARG"; exit 0; fi
  for i in $(seq 1 "$N"); do
    up=$(rate_mbit "$i" up) down=$(rate_mbit "$i" down)
    egress="" ingress=""
    for j in $(seq 1 "$N"); do
      [ "$i" -eq "$j" ] && continue
      egress="$egress tc filter add dev eth0 protocol ip parent 1: prio 1 u32 match ip dst ${ips[$((j-1))]}/32 flowid 1:20;"
      ingress="$ingress tc filter add dev ifb0 protocol ip parent 1: prio 1 u32 match ip src ${ips[$((j-1))]}/32 flowid 1:20;"
    done
    # Egress: beacon traffic goes to an HTB class capped at the upload rate, whose leaf is netem. The pfifo under
    # netem keeps packets in order, so the jitter does not reorder them. Ingress is redirected to an IFB device
    # and capped at the download rate there. Other traffic bypasses HTB (default 0).
    # The bursts are 10 ms of traffic: with the one-packet burst tc picks by default, HTB delivers well under
    # the configured rate in this VM.
    in_netns "${containers[$((i-1))]}" "
      set -e
      tc qdisc del dev eth0 root 2>/dev/null || true
      tc qdisc del dev eth0 ingress 2>/dev/null || true
      ip link del ifb0 2>/dev/null || true
      tc qdisc add dev eth0 root handle 1: htb default 0
      tc class add dev eth0 parent 1: classid 1:20 htb rate ${up}mbit ceil ${up}mbit burst $(( up * 1250 )) cburst $(( up * 1250 )) quantum 1514
      tc qdisc add dev eth0 parent 1:20 handle 20: netem $(netem_args "$i" "$ARG")
      tc qdisc add dev eth0 parent 20:1 handle 21: pfifo limit 100000
      $egress
      ip link add ifb0 type ifb
      ip link set ifb0 up
      tc qdisc add dev eth0 handle ffff: ingress
      tc filter add dev eth0 parent ffff: protocol ip u32 match u32 0 0 action mirred egress redirect dev ifb0
      tc qdisc add dev ifb0 root handle 1: htb default 0
      tc class add dev ifb0 parent 1: classid 1:20 htb rate ${down}mbit ceil ${down}mbit burst $(( down * 1250 )) cburst $(( down * 1250 )) quantum 1514
      tc qdisc add dev ifb0 parent 1:20 handle 20: pfifo limit 100000
      $ingress
    "
    echo "node $i: delay $(delay_ms "$i")ms +-$(( $(delay_ms "$i") / 10 ))ms, up ${up}mbit, down ${down}mbit, loss ${ARG}%"
  done
  ;;

loss)
  for i in $(seq 1 "$N"); do
    if [ "$MODEL" = devnet ]; then
      script=""
      for j in $(seq 1 "$N"); do
        [ "$i" -eq "$j" ] && continue
        h=$(printf '%x' $((256 + j)))
        script="$script tc qdisc change dev eth0 parent 1:$h handle $h: netem $(path_netem "$i" "$j" "$ARG");"
      done
      in_netns "${containers[$((i-1))]}" "$script"
      continue
    fi
    in_netns "${containers[$((i-1))]}" "tc qdisc change dev eth0 parent 1:20 handle 20: netem $(netem_args "$i" "$ARG")"
  done
  echo "loss ${ARG}% on $N nodes"
  ;;

clear)
  for i in $(seq 1 "$N"); do
    in_netns "${containers[$((i-1))]}" "tc qdisc del dev eth0 root 2>/dev/null; tc qdisc del dev eth0 ingress 2>/dev/null; tc qdisc del dev eth0 clsact 2>/dev/null; ip link del ifb0 2>/dev/null; ip link del ifb1 2>/dev/null; true"
  done
  echo "shaping removed on $N nodes"
  ;;

counters)
  # Bytes that went through the shaped classes: every byte a node sent to, and received from, other beacon nodes.
  updev=eth0
  if [ "$MODEL" = devnet ]; then updev=ifb1; fi
  for i in $(seq 1 "$N"); do
    in_netns "${containers[$((i-1))]}" "
      tx=\$(tc -s class show dev $updev classid 1:20 | awk '/Sent/ {print \$2; exit}')
      rx=\$(tc -s class show dev ifb0 classid 1:20 | awk '/Sent/ {print \$2; exit}')
      echo $i \${tx:-0} \${rx:-0}
    " || echo "node $i does not answer" >&2
  done
  ;;

queues)
  # The uplink and downlink queues of every node, as tc prints them: sent, dropped, backlog.
  for i in $(seq 1 "$N"); do
    in_netns "${containers[$((i-1))]}" "
      echo $i up \$(tc -s qdisc show dev ifb1 | grep -A2 'parent 1:20' | tr '\n' ' ')
      echo $i down \$(tc -s qdisc show dev ifb0 | grep -A2 'parent 1:20' | tr '\n' ' ')
    " || echo "node $i does not answer" >&2
  done
  ;;

helpers)
  for i in $(seq 1 "$N"); do
    h=$(helper_of "${containers[$((i-1))]}")
    docker rm -f "$h" >/dev/null 2>&1 || true
    docker run -d --name "$h" --privileged --network "container:${containers[$((i-1))]}" "$HELPER" sleep infinity >/dev/null
  done
  echo "$N helpers started"
  ;;

helpers-stop)
  for i in $(seq 1 "$N"); do
    docker rm -f "$(helper_of "${containers[$((i-1))]}")" >/dev/null 2>&1 || true
  done
  ;;

sample)
  # The helper of each small and large node writes its uplink and downlink queues four times a second, until
  # sample-stop. The queues of a supernode do not fill: its counters at the edges of a window are enough.
  [ "$USE_HELPERS" = 1 ] || { echo "sample needs the helpers: net.sh $ENCLAVE helpers" >&2; exit 1; }
  n=0
  for i in $(seq 1 "$N"); do
    [ "$(class_of "$i")" = super ] && continue
    docker exec -d "$(helper_of "${containers[$((i-1))]}")" sh -c "
      echo \$\$ > /tmp/queue.pid
      while true; do
        echo \"\$(date +%s) up \$(tc -s qdisc show dev ifb1 | grep -A2 'parent 1:20' | tr '\n' ' ')\"
        echo \"\$(date +%s) down \$(tc -s qdisc show dev ifb0 | grep -A2 'parent 1:20' | tr '\n' ' ')\"
        sleep 0.25
      done > /tmp/queue.txt 2>/dev/null"
    n=$((n + 1))
  done
  echo "sampling the queues of $n nodes"
  ;;

sample-stop)
  for i in $(seq 1 "$N"); do
    [ "$(class_of "$i")" = super ] && continue
    docker exec "$(helper_of "${containers[$((i-1))]}")" sh -c 'kill "$(cat /tmp/queue.pid)" 2>/dev/null; cat /tmp/queue.txt; rm -f /tmp/queue.txt /tmp/queue.pid' \
      > "$ARG/queue-node$i.txt" 2>/dev/null || true
  done
  echo "queue samples in $ARG"
  ;;

show)
  for i in $(seq 1 "$N"); do
    if [ "$MODEL" = devnet ]; then
      echo "== node $i ${containers[$((i-1))]%%--*} ${ips[$((i-1))]}: $(class_of "$i") in $(region_of "$i"), up $(rate_kbit "$i" up)kbit, down $(rate_kbit "$i" down)kbit"
      in_netns "${containers[$((i-1))]}" "tc -s qdisc show dev ifb1 | grep -A2 'parent 1:20'; tc -s qdisc show dev ifb0 | grep -A2 'parent 1:20'; tc qdisc show dev eth0 | grep -c netem | sed 's/^/paths: /'"
      continue
    fi
    echo "== node $i ${containers[$((i-1))]%%--*} ${ips[$((i-1))]}: delay $(delay_ms "$i")ms, up $(rate_mbit "$i" up)mbit, down $(rate_mbit "$i" down)mbit"
    in_netns "${containers[$((i-1))]}" "ip route show type unreachable | wc -l | sed 's/^/unreachable routes: /'; tc -s qdisc show dev eth0 | grep -E 'qdisc|Sent' | head -8; tc qdisc show dev ifb0 2>/dev/null | head -3"
  done
  ;;

*)
  echo "unknown command $CMD" >&2
  exit 1
  ;;
esac
}

main "$@"; exit
