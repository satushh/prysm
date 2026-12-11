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
# Only traffic between beacon nodes is touched. Beacon-to-execution and validator-to-beacon traffic is left
# alone: delaying it makes validators miss their duties, which is not what is measured here.
#
# Topology: node i is linked to nodes i +- OFFSETS (mod N), a circulant graph. With 12 nodes and "1 5" every
# node has 4 peers and the diameter is 3. Links are cut with unreachable routes in both nodes.
# Shaping, per node: egress delay 50 + (37 i mod 101) ms with 10% jitter (no reordering), so one-way latencies
# are 50 to 150 ms and round trips 100 to 300 ms; 50 Mbit/s up and 100 Mbit/s down, except FAST_NODES at 1 Gbit/s.
set -euo pipefail

# The script runs from a function, so that bash reads all of it first: editing the file during a run is then harmless.
main() {

ENCLAVE=${1:?enclave}
CMD=${2:?topology|shape|loss|clear|counters|show}
ARG=${3:-0}

OFFSETS=${OFFSETS:-"1 5"}
FAST_NODES=${FAST_NODES:-"1 7"}
UP_MBIT=${UP_MBIT:-50}
DOWN_MBIT=${DOWN_MBIT:-100}
FAST_MBIT=${FAST_MBIT:-1000}
HELPER=${HELPER:-ghcr.io/nicolaka/netshoot:latest}

containers=()
while IFS= read -r name; do containers+=("$name"); done < <(
  docker ps --filter "network=kt-$ENCLAVE" --format '{{.Names}}' | grep -E '^cl-[0-9]+-' | sort -V
)
N=${#containers[@]}
[ "$N" -gt 0 ] || { echo "no beacon node in enclave $ENCLAVE" >&2; exit 1; }

ips=()
for c in "${containers[@]}"; do
  ips+=("$(docker inspect "$c" --format "{{(index .NetworkSettings.Networks \"kt-$ENCLAVE\").IPAddress}}")")
done

# in_netns <container> <script>: runs a shell script in the network namespace of a container.
in_netns() {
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
    in_netns "${containers[$((i-1))]}" "tc qdisc change dev eth0 parent 1:20 handle 20: netem $(netem_args "$i" "$ARG")"
  done
  echo "loss ${ARG}% on $N nodes"
  ;;

clear)
  for i in $(seq 1 "$N"); do
    in_netns "${containers[$((i-1))]}" "tc qdisc del dev eth0 root 2>/dev/null; tc qdisc del dev eth0 ingress 2>/dev/null; ip link del ifb0 2>/dev/null; true"
  done
  echo "shaping removed on $N nodes"
  ;;

counters)
  # Bytes that went through the shaped classes: every byte a node sent to, and received from, other beacon nodes.
  for i in $(seq 1 "$N"); do
    in_netns "${containers[$((i-1))]}" "
      tx=\$(tc -s class show dev eth0 classid 1:20 | awk '/Sent/ {print \$2; exit}')
      rx=\$(tc -s class show dev ifb0 classid 1:20 | awk '/Sent/ {print \$2; exit}')
      echo $i \${tx:-0} \${rx:-0}
    "
  done
  ;;

show)
  for i in $(seq 1 "$N"); do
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
