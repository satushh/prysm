package woof

import (
	"math/rand/v2"
	"slices"
	"sort"
	"time"

	"github.com/OffchainLabs/prysm/v7/beacon-chain/core/pq"
	ethpb "github.com/OffchainLabs/prysm/v7/proto/prysm/v1alpha1"
	"github.com/libp2p/go-libp2p/core/peer"
)

// addChunk keeps the valid chunk of index, pushes it, and schedules its announcement.
// Once the node holds every chunk, it rebuilds the aggregate. With erasure coding, it rebuilds it
// once it holds as many chunks as the coding has data chunks.
//
// Spec: Dissemination
func (e *Engine) addChunk(agg *aggregate, index int, chunk *ethpb.ProofChunk) {
	now := time.Now()
	if agg.have == 0 {
		agg.firstAt = now
	}

	agg.chunks[index] = chunk
	agg.have = agg.have.with(index)
	ready := agg.have.count() >= pq.RequiredProofChunks()
	agg.tracker.Retained(index, now, ready)
	for _, ps := range agg.peers {
		delete(ps.requests, index)
	}

	if agg.announce.IsZero() {
		agg.announce = now.Add(e.cfg.AnnounceInterval)
	}

	e.push(agg, index, now)

	if ready && !agg.done {
		e.complete(agg)
	}
}

// push sends the chunk of index to PushPeers peers not known to hold it, those pushed the fewest chunks first.
// Pushes stop PushPhase after the first chunk became valid, except for the aggregator.
// With erasure coding, a peer known to hold the chunks that rebuild the proof is not pushed more.
func (e *Engine) push(agg *aggregate, index int, now time.Time) {
	if agg.invalid || (!agg.own && now.Sub(agg.firstAt) >= e.cfg.PushPhase) || e.withholds(agg) {
		return
	}

	required := pq.RequiredProofChunks()
	candidates := make([]peer.ID, 0)
	for _, p := range e.transport.Peers(agg.topic) {
		if ps := agg.peers[p]; ps == nil || (!ps.holds.has(index) && ps.holds.count() < required) {
			candidates = append(candidates, p)
		}
	}

	rand.Shuffle(len(candidates), func(i, j int) { candidates[i], candidates[j] = candidates[j], candidates[i] })
	slices.SortStableFunc(candidates, func(a, b peer.ID) int {
		return pushedCount(agg, a) - pushedCount(agg, b)
	})

	sent := 0
	for _, p := range candidates {
		if sent == e.cfg.PushPeers {
			return
		}

		if e.sendChunk(agg, p, agg.peer(p), index) {
			sent++
		}
	}
}

// pushedCount returns the number of chunks of agg the node sent peer p.
func pushedCount(agg *aggregate, p peer.ID) int {
	ps := agg.peers[p]
	if ps == nil {
		return 0
	}

	return len(ps.sent.indices())
}

// serve sends peer p the requested chunks the node holds and did not send p before.
func (e *Engine) serve(agg *aggregate, p peer.ID, ps *peerState, request chunkSet) {
	if agg.invalid || e.withholds(agg) {
		return
	}

	for _, index := range (request & agg.have &^ ps.sent).indices() {
		e.sendChunk(agg, p, ps, index)
	}
}

// announce sends the have of the node to each peer it changed for since the node last told it.
// It skips peers known to hold every chunk, as they have nothing left to request or push.
// With erasure coding, these are the peers known to hold the chunks that rebuild the proof.
// With AnnouncePeers set, it tells that many peers at most, and leaves the others to the next rounds.
//
// Spec: Dissemination, Announce
func (e *Engine) announce(agg *aggregate, now time.Time) {
	agg.announce = time.Time{}
	required := pq.RequiredProofChunks()
	peers := e.transport.Peers(agg.topic)
	if e.cfg.AnnouncePeers <= 0 {
		for _, p := range peers {
			ps := agg.peer(p)
			if ps.told != agg.have && ps.holds.count() < required {
				e.sendMetadata(agg, p, ps, 0)
			}
		}

		return
	}

	if len(peers) == 0 {
		return
	}

	// The peers are taken in turn, in the order of their IDs: a round goes on after the last peer told.
	// The first round of an aggregate starts at a random peer.
	peers = slices.Clone(peers)
	slices.Sort(peers)
	start := rand.IntN(len(peers))
	if agg.inTurn {
		start = sort.Search(len(peers), func(i int) bool { return peers[i] > agg.toldLast }) % len(peers)
	}

	told := 0
	for i := range peers {
		p := peers[(start+i)%len(peers)]
		ps := agg.peer(p)
		// A peer the announcement is omitted for does not count towards AnnouncePeers.
		if ps.told == agg.have || ps.holds.count() >= required {
			continue
		}

		// Peers are left to tell: they get the next round, AnnounceInterval after this one.
		if told == e.cfg.AnnouncePeers {
			agg.announce = now.Add(e.cfg.AnnounceInterval)
			return
		}

		if e.sendMetadata(agg, p, ps, 0) {
			told++
			agg.toldLast, agg.inTurn = p, true
		}
	}
}

// request asks peers for the missing chunks they announced, the rarest first, with at most MaxRequestsPerPeer
// requests outstanding per peer. A request not served in time is retried, from another peer if one announced the chunk.
// With erasure coding, it only asks for the chunks the node still needs to rebuild the proof, and RequestSurplus more.
func (e *Engine) request(agg *aggregate, now time.Time) {
	if agg.done || agg.invalid || now.Sub(agg.trackedAt) < e.cfg.RequestDelay {
		return
	}

	for _, ps := range agg.peers {
		for index, deadline := range ps.requests {
			if now.After(deadline) {
				delete(ps.requests, index)
				ps.timedOut = ps.timedOut.with(index)
				requestTimeouts.Inc()
			}
		}
	}

	requested := agg.requested()
	missing := allChunks &^ agg.have &^ requested
	if missing == 0 {
		return
	}

	// Requests the node can still make: every missing chunk, or with erasure coding those that rebuild the proof.
	budget := missing.count()
	if k := pq.CodedDataChunks(); k != 0 {
		budget = min(budget, k+e.cfg.RequestSurplus-agg.have.count()-requested.count())
		if budget <= 0 {
			return
		}
	}

	peers := make([]peer.ID, 0, len(agg.peers))
	for p, ps := range agg.peers {
		if ps.announced&missing != 0 {
			peers = append(peers, p)
		}
	}

	if len(peers) == 0 {
		return
	}

	rand.Shuffle(len(peers), func(i, j int) { peers[i], peers[j] = peers[j], peers[i] })

	// The rarest chunks first, those announced by the fewest peers.
	chunks := missing.indices()
	rand.Shuffle(len(chunks), func(i, j int) { chunks[i], chunks[j] = chunks[j], chunks[i] })
	slices.SortStableFunc(chunks, func(a, b int) int {
		return announcedCount(agg, a) - announcedCount(agg, b)
	})

	deadline := now.Add(e.cfg.RequestTimeout + time.Duration(agg.chunkSize())*e.cfg.RequestTimeoutPerByte)
	requests := make(map[peer.ID]chunkSet)
	for _, index := range chunks {
		if budget == 0 {
			break
		}

		if p, ok := e.requestPeer(agg, peers, index); ok {
			agg.peers[p].requests[index] = deadline
			requests[p] = requests[p].with(index)
			budget--
		}
	}

	for p, request := range requests {
		if e.sendMetadata(agg, p, agg.peers[p], request) {
			continue
		}

		for _, index := range request.indices() {
			delete(agg.peers[p].requests, index)
		}
	}
}

// requestPeer returns a peer to request the chunk of index from: one that announced it and has room for a request,
// preferring those it did not time out on before.
func (e *Engine) requestPeer(agg *aggregate, peers []peer.ID, index int) (peer.ID, bool) {
	fallback, found := peer.ID(""), false
	for _, p := range peers {
		ps := agg.peers[p]
		if !ps.announced.has(index) || len(ps.requests) >= e.cfg.MaxRequestsPerPeer {
			continue
		}

		if !ps.timedOut.has(index) {
			return p, true
		}

		if !found {
			fallback, found = p, true
		}
	}

	return fallback, found
}

// announcedCount returns the number of peers that announced the chunk of index.
func announcedCount(agg *aggregate, index int) int {
	count := 0
	for _, ps := range agg.peers {
		if ps.announced.has(index) {
			count++
		}
	}

	return count
}

// sendChunk sends peer p the chunk of index, with the header if p is not known to hold it.
// It returns whether the message was queued.
func (e *Engine) sendChunk(agg *aggregate, p peer.ID, ps *peerState, index int) bool {
	piece := &ethpb.AggregatePiece{Chunk: agg.chunks[index]}
	if !ps.hasHeader {
		piece.SignedHeader = []*ethpb.SignedAggregateHeaderPQ{agg.header}
	}

	msg, err := encodeMessage(agg.key, nil, piece)
	if err != nil {
		log.WithError(err).Error("Could not encode a proof chunk")
		return false
	}

	if err := e.transport.Send(p, agg.topic, msg); err != nil {
		log.WithError(err).WithField("peer", p).Debug("Could not send a proof chunk")
		return false
	}

	countSent(kindChunk, msg)
	ps.sent = ps.sent.with(index)
	ps.holds = ps.holds.with(index)
	ps.hasHeader = true
	return true
}

// sendMetadata sends peer p the have of the node, and request. It returns whether the message was queued.
func (e *Engine) sendMetadata(agg *aggregate, p peer.ID, ps *peerState, request chunkSet) bool {
	metadata := &ethpb.ProofChunkMetadata{Have: agg.have.bitvector(), Request: request.bitvector()}
	msg, err := encodeMessage(agg.key, metadata, nil)
	if err != nil {
		log.WithError(err).Error("Could not encode proof chunk metadata")
		return false
	}

	if err := e.transport.Send(p, agg.topic, msg); err != nil {
		log.WithError(err).WithField("peer", p).Debug("Could not send proof chunk metadata")
		return false
	}

	kind := kindAnnounce
	if request != 0 {
		kind = kindRequest
	}

	countSent(kind, msg)
	ps.told = agg.have
	return true
}
