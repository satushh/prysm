package woof

import (
	"slices"
	"testing"
	"time"

	"github.com/OffchainLabs/prysm/v7/testing/require"
	"github.com/libp2p/go-libp2p/core/peer"
)

// taken returns the messages sent since the last call, in order, and forgets them.
func (t *recordingTransport) taken() []sentMessage {
	t.mu.Lock()
	defer t.mu.Unlock()

	sent := t.sent
	t.sent = nil

	return sent
}

// announcedTo returns the peers of the announcements among msgs, in order: the messages that only tell a have.
func announcedTo(msgs []sentMessage) []peer.ID {
	peers := make([]peer.ID, 0, len(msgs))
	for _, m := range msgs {
		if m.msg.metadata != nil && m.msg.piece == nil && chunkSetOf(m.msg.metadata.Request) == 0 {
			peers = append(peers, m.to)
		}
	}

	return peers
}

// inTurn returns whether told lists consecutive peers of the sorted peers, wrapping around.
func inTurn(peers, told []peer.ID) bool {
	sorted := slices.Sorted(slices.Values(peers))
	for i := 1; i < len(told); i++ {
		at := slices.Index(sorted, told[i-1])
		if at < 0 || sorted[(at+1)%len(sorted)] != told[i] {
			return false
		}
	}

	return true
}

// TestAnnouncePeers checks the rounds of announcements of ANNOUNCE_PEERS: a round tells that many peers at most,
// the peers are taken in turn, and the rounds stop once every peer was told the current have.
func TestAnnouncePeers(t *testing.T) {
	peers := []peer.ID{"p1", "p2", "p3", "p4", "p5"}

	// start returns an engine that announces to two peers per round, with its transport and an aggregate.
	start := func(t *testing.T) (*Engine, *recordingTransport, *fixture) {
		transport := &recordingTransport{peers: slices.Clone(peers)}
		cfg := testConfig()
		cfg.PushPhase = 0
		cfg.AnnouncePeers = 2
		e := New(cfg, transport, newFakeBackend())
		t.Cleanup(e.Close)

		return e, transport, newFixture(t, 10, 3, 200000)
	}

	// round runs the timers of e at after from now, and returns the peers the round announced to.
	round := func(e *Engine, transport *recordingTransport, after time.Duration) []peer.ID {
		inLoop(e, func() { e.tick(time.Now().Add(after)) })
		return announcedTo(transport.taken())
	}

	t.Run("two peers per round, each peer once, in turn", func(t *testing.T) {
		e, transport, f := start(t)

		e.Receive(testTopic, "p1", f.piece(t, 0, true))
		first := round(e, transport, time.Second)
		second := round(e, transport, 2*time.Second)
		third := round(e, transport, 3*time.Second)
		require.Equal(t, 2, len(first))
		require.Equal(t, 2, len(second))
		require.Equal(t, 1, len(third))
		require.Equal(t, 0, len(round(e, transport, 4*time.Second)))

		told := slices.Concat(first, second, third)
		require.DeepEqual(t, slices.Sorted(slices.Values(peers)), slices.Sorted(slices.Values(told)))
		require.Equal(t, true, inTurn(peers, told))
	})

	t.Run("no round before the announce interval", func(t *testing.T) {
		e, transport, f := start(t)

		e.Receive(testTopic, "p1", f.piece(t, 0, true))
		require.Equal(t, 2, len(round(e, transport, time.Second)))

		// The next round comes ANNOUNCE_INTERVAL after the first one, not at the next tick.
		inLoop(e, func() { e.tick(time.Now().Add(time.Second + e.cfg.AnnounceInterval/2)) })
		require.Equal(t, 0, len(announcedTo(transport.taken())))
	})

	t.Run("a peer that holds every chunk is omitted and does not count", func(t *testing.T) {
		e, transport, f := start(t)

		e.Receive(testTopic, "p2", f.metadata(t, allChunks, 0))
		e.Receive(testTopic, "p1", f.piece(t, 0, true))
		first := round(e, transport, time.Second)
		second := round(e, transport, 2*time.Second)
		require.Equal(t, 2, len(first))
		require.Equal(t, 2, len(second))
		require.Equal(t, 0, len(round(e, transport, 3*time.Second)))
		require.Equal(t, false, slices.Contains(slices.Concat(first, second), peer.ID("p2")))
	})

	t.Run("rounds resume when have changes, after the last peer told", func(t *testing.T) {
		e, transport, f := start(t)

		// The first round tells two peers chunk 0. Chunk 1 then arrives: every peer is to be told again.
		e.Receive(testTopic, "p1", f.piece(t, 0, true))
		told := round(e, transport, time.Second)
		require.Equal(t, 2, len(told))
		e.Receive(testTopic, "p1", f.piece(t, 1, false))

		latest := make(map[peer.ID]chunkSet)
		for i := 2; i <= 5; i++ {
			inLoop(e, func() { e.tick(time.Now().Add(time.Duration(i) * time.Second)) })
			msgs := transport.taken()
			for _, m := range msgs {
				latest[m.to] = chunkSetOf(m.msg.metadata.Have)
			}

			told = append(told, announcedTo(msgs)...)
		}

		// Two peers were told twice, the rounds went on in turn, and every peer knows both chunks.
		require.Equal(t, 7, len(told))
		require.Equal(t, true, inTurn(peers, told))
		for _, p := range peers {
			require.Equal(t, chunkSet(0b11), latest[p])
		}

		require.Equal(t, 0, len(round(e, transport, 6*time.Second)))
	})

	t.Run("a request tells the peer", func(t *testing.T) {
		transport := &recordingTransport{peers: slices.Clone(peers)}
		cfg := testConfig()
		cfg.PushPhase = 0
		cfg.RequestDelay = 0
		cfg.AnnouncePeers = 2
		e := New(cfg, transport, newFakeBackend())
		t.Cleanup(e.Close)
		f := newFixture(t, 10, 3, 200000)

		// The node holds chunk 0, and requests chunk 1 from p2 before its first round: the request carries its have.
		e.Receive(testTopic, "p1", f.piece(t, 0, true))
		e.Receive(testTopic, "p2", f.metadata(t, 0b10, 0))
		inLoop(e, func() { e.tick(time.Now()) })
		require.Equal(t, chunkSet(0b10), requestsOf(transport.sentTo("p2")))

		told := slices.Concat(round(e, transport, time.Second), round(e, transport, 2*time.Second), round(e, transport, 3*time.Second))
		require.Equal(t, 4, len(told))
		require.Equal(t, false, slices.Contains(told, peer.ID("p2")))
	})

	t.Run("zero tells every peer at once", func(t *testing.T) {
		transport := &recordingTransport{peers: slices.Clone(peers)}
		cfg := testConfig()
		cfg.PushPhase = 0
		e := New(cfg, transport, newFakeBackend())
		t.Cleanup(e.Close)
		f := newFixture(t, 10, 3, 200000)

		e.Receive(testTopic, "p1", f.piece(t, 0, true))
		require.Equal(t, 5, len(round(e, transport, time.Second)))
	})
}
