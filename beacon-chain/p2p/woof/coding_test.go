package woof

import (
	"bytes"
	"context"
	"fmt"
	"testing"
	"time"

	"github.com/OffchainLabs/prysm/v7/beacon-chain/core/pq"
	"github.com/OffchainLabs/prysm/v7/consensus-types/primitives"
	"github.com/OffchainLabs/prysm/v7/crypto/hash"
	ethpb "github.com/OffchainLabs/prysm/v7/proto/prysm/v1alpha1"
	"github.com/OffchainLabs/prysm/v7/testing/require"
	"github.com/libp2p/go-libp2p/core/peer"
	wagglepb "github.com/sukunrt/go-waggle/pb"
)

const testDataChunks = pq.DefaultCodedDataChunks // Data chunks of the erasure coding of the tests.

// processBackend is a fakeBackend whose ProcessAggregate returns err after recording the aggregate.
type processBackend struct {
	*fakeBackend
	err error
}

// ProcessAggregate records aggregate, and returns b.err.
func (b *processBackend) ProcessAggregate(ctx context.Context, aggregate *Aggregate) error {
	if err := b.fakeBackend.ProcessAggregate(ctx, aggregate); err != nil {
		return err
	}

	return b.err
}

// codeChunks turns the erasure coding of proof chunks on with k data chunks, until the end of the test.
func codeChunks(t *testing.T, k int) {
	t.Helper()
	require.NoError(t, pq.SetProofChunkCoding(k))
	t.Cleanup(func() { require.NoError(t, pq.SetProofChunkCoding(0)) })
}

// fixtureOf returns an aggregate of aggregator at slot whose header commits to chunks, whatever they are.
// It has no signed aggregate: its chunks need not be those of a proof.
func fixtureOf(t *testing.T, slot primitives.Slot, aggregator primitives.ValidatorIndex, chunks [][]byte) *fixture {
	require.Equal(t, pq.TotalProofChunks, len(chunks))

	layers := make([][][32]byte, pq.ProofChunkInclusionProofDepth+1)
	layers[0] = make([][32]byte, pq.TotalProofChunks)
	for i, chunk := range chunks {
		layers[0][i] = hash.Hash(chunk)
	}

	for depth := 1; depth <= pq.ProofChunkInclusionProofDepth; depth++ {
		below := layers[depth-1]
		layers[depth] = make([][32]byte, len(below)/2)
		for i := range layers[depth] {
			layers[depth][i] = hash.Hash(append(bytes.Clone(below[2*i][:]), below[2*i+1][:]...))
		}
	}

	root := layers[pq.ProofChunkInclusionProofDepth][0]
	messages := make([]*ethpb.ProofChunk, pq.TotalProofChunks)
	for i, chunk := range chunks {
		branch := make([][]byte, pq.ProofChunkInclusionProofDepth)
		for depth := range branch {
			sibling := layers[depth][(i>>depth)^1]
			branch[depth] = sibling[:]
		}

		messages[i] = &ethpb.ProofChunk{Index: []byte{byte(i)}, Chunk: chunk, ChunkInclusionProof: branch}
	}

	base := newFixture(t, slot, aggregator, 1000)
	header := &ethpb.SignedAggregateHeaderPQ{
		Message:   &ethpb.AggregateHeaderPQ{AggregatorIndex: aggregator, Aggregate: base.signed.Message.Aggregate, ProofChunksRoot: root[:]},
		Signature: base.signed.Signature,
	}

	headerRoot, err := header.Message.HashTreeRoot()
	require.NoError(t, err)
	raw, err := (&ethpb.AggregateID{Slot: slot, AggregatorIndex: aggregator, HeaderRoot: headerRoot[:]}).MarshalSSZ()
	require.NoError(t, err)

	return &fixture{header: header, key: aggregateKey(raw), chunks: messages, root: root}
}

// state returns the chunks e holds of the aggregate of f, whether it rebuilt its proof, and whether it found it invalid.
func state(e *Engine, f *fixture) (have chunkSet, done, invalid bool) {
	inLoop(e, func() {
		if agg, ok := e.aggregates[f.key]; ok {
			have, done, invalid = agg.have, agg.done, agg.invalid
		}
	})

	return have, done, invalid
}

// waitHeld waits until e holds the chunks want of the aggregate of f.
func waitHeld(t *testing.T, e *Engine, f *fixture, want chunkSet) {
	t.Helper()
	deadline := time.Now().Add(10 * time.Second)
	for {
		have, _ := held(e, f)
		if have == want {
			return
		}

		if time.Now().After(deadline) {
			t.Fatalf("holds chunks %#x, want %#x", uint64(have), uint64(want))
		}

		time.Sleep(time.Millisecond)
	}
}

// chunksOf returns the chunk messages among msgs.
func chunksOf(msgs []*message) []*ethpb.ProofChunk {
	chunks := make([]*ethpb.ProofChunk, 0)
	for _, msg := range msgs {
		if msg.piece != nil {
			chunks = append(chunks, msg.piece.Chunk)
		}
	}

	return chunks
}

// requestsOf returns the chunks requested by msgs.
func requestsOf(msgs []*message) chunkSet {
	requested := chunkSet(0)
	for _, msg := range msgs {
		if msg.metadata != nil {
			requested |= chunkSetOf(msg.metadata.Request)
		}
	}

	return requested
}

// TestCodedChunks checks the engine with erasure coded chunks: a node rebuilds an aggregate from any
// testDataChunks chunks, then holds and serves every chunk.
func TestCodedChunks(t *testing.T) {
	const (
		p1 = peer.ID("p1")
		p2 = peer.ID("p2")
		p3 = peer.ID("p3")
	)

	// Chunks a node receives first: the odd chunks but chunk 1, data and parity, one short of rebuilding the proof.
	first := make([]int, 0, testDataChunks-1)
	for i := 3; i < pq.TotalProofChunks; i += 2 {
		first = append(first, i)
	}

	require.Equal(t, testDataChunks-1, len(first))
	firstSet := chunkSet(0)
	for _, i := range first {
		firstSet = firstSet.with(i)
	}

	// receiveFirst gives e the chunks of first from p1, the header with the first one.
	receiveFirst := func(t *testing.T, e *Engine, f *fixture) {
		for n, i := range first {
			e.Receive(testTopic, p1, f.piece(t, i, n == 0))
		}

		have, done, invalid := state(e, f)
		require.Equal(t, firstSet, have)
		require.Equal(t, false, done || invalid)
	}

	const last = 2 // A data chunk that is not in first.
	require.Equal(t, false, firstSet.has(last))

	t.Run("rebuilds from the data chunks count, then holds and serves every chunk", func(t *testing.T) {
		codeChunks(t, testDataChunks)
		transport := &recordingTransport{peers: []peer.ID{p1, p2}}
		backend := newFakeBackend()
		cfg := testConfig()
		cfg.PushPhase = 0
		e := New(cfg, transport, backend)
		t.Cleanup(e.Close)
		f := newFixture(t, 10, 3, 200000)

		receiveFirst(t, e, f)
		require.Equal(t, 0, len(backend.processed))

		e.Receive(testTopic, p1, f.piece(t, last, false))
		select {
		case got := <-backend.processed:
			require.DeepEqual(t, f.signed, got.Signed)
		case <-time.After(10 * time.Second):
			t.Fatal("the aggregate was not rebuilt")
		}

		// Once validated, the node holds the 64 chunks, with their inclusion proofs.
		waitHeld(t, e, f, allChunks)
		inLoop(e, func() {
			for i, chunk := range e.aggregates[f.key].chunks {
				require.DeepEqual(t, f.chunks[i], chunk)
				require.NoError(t, pq.VerifyProofChunk(chunk, f.root))
			}
		})

		// It announces them to p2. p1 sent enough chunks to rebuild the proof itself: it has nothing to request.
		require.Equal(t, 0, len(backend.penalties()))
		_ = transport.sentTo(p1)
		_ = transport.sentTo(p2)
		inLoop(e, func() { e.tick(time.Now().Add(time.Second)) })
		require.Equal(t, 0, len(transport.sentTo(p1)))
		toP2 := transport.sentTo(p2)
		require.Equal(t, 1, len(toP2))
		require.Equal(t, allChunks, chunkSetOf(toP2[0].metadata.Have))

		// It serves a chunk it never received.
		const computed = 4
		require.Equal(t, false, firstSet.has(computed))
		e.Receive(testTopic, p2, f.metadata(t, 0, chunkSet(0).with(computed)))
		_, _ = held(e, f)
		served := transport.sentTo(p2)
		require.Equal(t, 1, len(served))
		require.Equal(t, 1, len(served[0].piece.SignedHeader))
		require.DeepEqual(t, f.chunks[computed], served[0].piece.Chunk)
		require.Equal(t, 0, len(backend.penalties()))
	})

	t.Run("an ignored aggregate is held in full, a rejected one is not", func(t *testing.T) {
		codeChunks(t, testDataChunks)
		for name, c := range map[string]struct {
			err  error
			want chunkSet
		}{
			"ignored":  {err: fmt.Errorf("%w: covered", ErrIgnore), want: allChunks},
			"rejected": {err: fmt.Errorf("%w: invalid proof", ErrReject), want: firstSet.with(last)},
		} {
			t.Run(name, func(t *testing.T) {
				transport := &recordingTransport{peers: []peer.ID{p1, p2}}
				backend := &processBackend{fakeBackend: newFakeBackend(), err: c.err}
				cfg := testConfig()
				cfg.PushPhase = 0
				e := New(cfg, transport, backend)
				t.Cleanup(e.Close)
				f := newFixture(t, 10, 3, 200000)

				receiveFirst(t, e, f)
				e.Receive(testTopic, p1, f.piece(t, last, false))
				<-backend.processed
				waitHeld(t, e, f, c.want)

				// The validation result is applied on the loop after the aggregate is processed: wait for it.
				deadline := time.Now().Add(10 * time.Second)
				for {
					_, _, invalid := state(e, f)
					if invalid == (c.want != allChunks) {
						break
					}

					require.Equal(t, true, time.Now().Before(deadline), "the validation result was not applied")
					time.Sleep(time.Millisecond)
				}

				// A rejected aggregate is not served.
				_ = transport.sentTo(p2)
				e.Receive(testTopic, p2, f.metadata(t, 0, chunkSet(0).with(last)))
				_, _ = held(e, f)
				require.Equal(t, c.want == allChunks, len(chunksOf(transport.sentTo(p2))) == 1)
			})
		}
	})

	t.Run("requests no more chunks than it needs", func(t *testing.T) {
		for name, c := range map[string]struct {
			surplus  int
			requests int
		}{
			"no surplus":      {surplus: 0, requests: 1},
			"surplus of one":  {surplus: 1, requests: 2},
			"surplus of many": {surplus: 10, requests: 2},
		} {
			t.Run(name, func(t *testing.T) {
				codeChunks(t, testDataChunks)
				transport := &recordingTransport{peers: []peer.ID{p1, p2, p3}}
				cfg := testConfig()
				cfg.RequestDelay = 0
				cfg.RequestSurplus = c.surplus
				backend := newFakeBackend()
				e := New(cfg, transport, backend)
				t.Cleanup(e.Close)
				f := newFixture(t, 10, 3, 200000)

				// The node is one chunk short, and two peers announce every chunk.
				receiveFirst(t, e, f)
				e.Receive(testTopic, p2, f.metadata(t, allChunks, 0))
				e.Receive(testTopic, p3, f.metadata(t, allChunks, 0))
				_, _ = held(e, f)
				_, _, _ = transport.sentTo(p1), transport.sentTo(p2), transport.sentTo(p3)

				now := time.Now()
				inLoop(e, func() { e.tick(now) })
				requested := requestsOf(transport.sentTo(p2)) | requestsOf(transport.sentTo(p3))
				require.Equal(t, c.requests, requested.count())
				require.Equal(t, chunkSet(0), requested&firstSet)

				// Nothing more is requested while these are outstanding.
				inLoop(e, func() { e.tick(now.Add(100 * time.Millisecond)) })
				require.Equal(t, chunkSet(0), requestsOf(transport.sentTo(p2))|requestsOf(transport.sentTo(p3)))

				// Once the proof is rebuilt, nothing is requested, even after the outstanding requests time out.
				e.Receive(testTopic, p2, f.piece(t, requested.indices()[0], false))
				<-backend.processed
				inLoop(e, func() { e.tick(now.Add(10 * time.Second)) })
				require.Equal(t, chunkSet(0), requestsOf(transport.sentTo(p2))|requestsOf(transport.sentTo(p3)))
				require.Equal(t, 0, len(backend.penalties()))
			})
		}
	})

	t.Run("without coding every missing chunk is requested", func(t *testing.T) {
		transport := &recordingTransport{peers: []peer.ID{p1, p2, p3}}
		cfg := testConfig()
		cfg.RequestDelay = 0
		cfg.RequestSurplus = 10
		e := New(cfg, transport, newFakeBackend())
		t.Cleanup(e.Close)
		f := newFixture(t, 10, 3, 200000)

		receiveFirst(t, e, f)
		e.Receive(testTopic, p2, f.metadata(t, allChunks, 0))
		e.Receive(testTopic, p3, f.metadata(t, allChunks, 0))
		_, _ = held(e, f)
		_, _, _ = transport.sentTo(p1), transport.sentTo(p2), transport.sentTo(p3)

		// One request per peer that announced missing chunks, as before the coding existed.
		inLoop(e, func() { e.tick(time.Now()) })
		require.Equal(t, 2, (requestsOf(transport.sentTo(p2)) | requestsOf(transport.sentTo(p3))).count())
		_, done, _ := state(e, f)
		require.Equal(t, false, done)
	})

	t.Run("chunks that are not the coding of a proof are not rebuilt", func(t *testing.T) {
		codeChunks(t, testDataChunks)
		proof := make([]byte, 200000)
		for i := range proof {
			proof[i] = byte(i * 31)
		}

		// The aggregator signs the root of 64 chunks, one of whose parity chunks is not the parity of the data.
		chunks := pq.ComputeProofChunks(proof)
		const bad = 40
		chunks[bad] = bytes.Clone(chunks[bad])
		chunks[bad][0] ^= 1
		f := fixtureOf(t, 10, 3, chunks)

		for name, indices := range map[string][]int{
			"node that holds the bad chunk":     {bad},
			"node that never saw the bad chunk": {},
		} {
			t.Run(name, func(t *testing.T) {
				transport := &recordingTransport{peers: []peer.ID{p1, p2}}
				backend := newFakeBackend()
				e := New(testConfig(), transport, backend)
				t.Cleanup(e.Close)

				// The node receives testDataChunks chunks: the data chunks, or the bad chunk with other chunks.
				for i := 0; len(indices) < testDataChunks; i++ {
					if i != bad {
						indices = append(indices, i)
					}
				}

				for n, i := range indices {
					e.Receive(testTopic, p1, f.piece(t, i, n == 0))
				}

				// Each chunk verifies against the signed root, so the sender is not penalized. The aggregate is invalid.
				have, done, invalid := state(e, f)
				require.Equal(t, testDataChunks, have.count())
				require.Equal(t, true, done && invalid)
				require.Equal(t, 0, len(backend.processed))
				require.Equal(t, 0, len(backend.penalties()))

				// It is not served.
				_ = transport.sentTo(p2)
				e.Receive(testTopic, p2, f.metadata(t, 0, chunkSet(0).with(indices[1])))
				_, _ = held(e, f)
				require.Equal(t, 0, len(chunksOf(transport.sentTo(p2))))
			})
		}
	})

	t.Run("chunk and message size limits follow the coding", func(t *testing.T) {
		codeChunks(t, testDataChunks)
		f := newFixture(t, 10, 3, pq.MaxStarkProofSize)
		require.Equal(t, 32769, len(f.chunks[0].Chunk))
		require.Equal(t, 23276-16384+32769, pieceLengthLimit())
		large := f.piece(t, 0, true)

		// With the coding, the largest coded chunk goes through with its header.
		_, err := decodeMessage(large)
		require.NoError(t, err)

		e := New(testConfig(), &recordingTransport{}, newFakeBackend())
		t.Cleanup(e.Close)
		e.Receive(testTopic, p1, large)
		have, _ := held(e, f)
		require.Equal(t, chunkSet(1), have)

		// A chunk above MAX_PROOF_CHUNK_SIZE, in a piece below max_piece_length as it carries no header.
		medium, err := encodeMessage(f.key, nil, &ethpb.AggregatePiece{Chunk: &ethpb.ProofChunk{
			Index:               []byte{0},
			Chunk:               make([]byte, pq.MaxProofChunkSize+1),
			ChunkInclusionProof: f.chunks[0].ChunkInclusionProof,
		}})
		require.NoError(t, err)
		_, err = decodeMessage(medium)
		require.NoError(t, err)

		// Without the coding, the limits are those of EIP-8529: these chunks are rejected when the message is decoded.
		require.NoError(t, pq.SetProofChunkCoding(0))
		require.Equal(t, 23276, pieceLengthLimit())
		require.Equal(t, MaxMessageSize, messageSizeLimit())
		for _, msg := range []*wagglepb.ObjectPieces{large, f.piece(t, 0, false), medium} {
			_, err = decodeMessage(msg)
			require.ErrorIs(t, err, ErrReject)
		}
	})
}

// TestWithholdChunks checks the debug mode of a node that announces and requests chunks, but never sends those
// of the aggregates of other nodes.
func TestWithholdChunks(t *testing.T) {
	const (
		p1 = peer.ID("p1")
		p2 = peer.ID("p2")
	)

	t.Run("announces and requests, but does not serve nor push", func(t *testing.T) {
		transport := &recordingTransport{peers: []peer.ID{p1, p2}}
		cfg := testConfig()
		cfg.RequestDelay = 0
		cfg.WithholdChunks = func() bool { return true }
		e := New(cfg, transport, newFakeBackend())
		t.Cleanup(e.Close)
		f := newFixture(t, 10, 3, 200000)

		// Within the push phase, a node pushes the chunks it receives. This one does not.
		e.Receive(testTopic, p1, f.piece(t, 0, true))
		e.Receive(testTopic, p1, f.piece(t, 1, false))
		e.Receive(testTopic, p1, f.metadata(t, 0b111, 0))
		_, _ = held(e, f)
		require.Equal(t, 0, len(chunksOf(transport.sentTo(p2))))

		// It announces the chunks it holds, and requests the one it misses.
		inLoop(e, func() { e.tick(time.Now().Add(time.Second)) })
		toP1, toP2 := transport.sentTo(p1), transport.sentTo(p2)
		require.Equal(t, chunkSet(0b100), requestsOf(toP1))
		require.Equal(t, 1, len(toP2))
		require.Equal(t, chunkSet(0b011), chunkSetOf(toP2[0].metadata.Have))

		// It does not serve them.
		e.Receive(testTopic, p2, f.metadata(t, 0, 0b011))
		_, _ = held(e, f)
		require.Equal(t, 0, len(chunksOf(transport.sentTo(p2))))
	})

	t.Run("sends its own aggregate", func(t *testing.T) {
		transport := &recordingTransport{peers: []peer.ID{p1, p2}}
		cfg := testConfig()
		cfg.WithholdChunks = func() bool { return true }
		e := New(cfg, transport, newFakeBackend())
		t.Cleanup(e.Close)
		f := newFixture(t, 10, 3, 200000)

		_, err := e.Publish(context.Background(), testTopic, f.signed)
		require.NoError(t, err)
		require.Equal(t, pq.TotalProofChunks, len(chunksOf(transport.sentTo(p1))))
		require.Equal(t, pq.TotalProofChunks, len(chunksOf(transport.sentTo(p2))))
	})
}

// TestPublishCoded checks that an aggregate reaches every node of a network with erasure coded chunks, under both
// profiles, with nodes that withhold chunks, and with announcements to two peers per round.
// Every honest node ends up with the 64 chunks.
func TestPublishCoded(t *testing.T) {
	const nodes = 12

	pull := DefaultConfig()
	pushes := DefaultConfig()
	pushes.PushPhase, pushes.RequestDelay = 250*time.Millisecond, 100*time.Millisecond
	capped, cappedPushes := pull, pushes
	capped.AnnouncePeers, cappedPushes.AnnouncePeers = 2, 2

	for name, c := range map[string]struct {
		cfg        Config
		dataChunks int
		withhold   []int
	}{
		"announce and pull":                   {cfg: pull, dataChunks: testDataChunks},
		"with pushes":                         {cfg: pushes, dataChunks: testDataChunks},
		"48 data chunks":                      {cfg: pull, dataChunks: 48},
		"withholding nodes":                   {cfg: pull, dataChunks: testDataChunks, withhold: []int{3, 8}},
		"withholding nodes, without coding":   {cfg: pull, withhold: []int{3, 8}},
		"withholding nodes, pushes, uncoded":  {cfg: pushes, withhold: []int{3, 8}},
		"withholding nodes, pushes and coded": {cfg: pushes, dataChunks: testDataChunks, withhold: []int{3, 8}},
		"announce cap":                        {cfg: capped, dataChunks: testDataChunks},
		"announce cap, without coding":        {cfg: capped},
		"announce cap, with pushes":           {cfg: cappedPushes, dataChunks: testDataChunks},
		"announce cap, withholding nodes":     {cfg: capped, dataChunks: testDataChunks, withhold: []int{3, 8}},
	} {
		t.Run(name, func(t *testing.T) {
			if c.dataChunks != 0 {
				codeChunks(t, c.dataChunks)
			}

			ctx, cancel := context.WithCancel(context.Background())
			defer cancel()

			net := &network{engines: make(map[peer.ID]*Engine), links: make(map[[2]peer.ID]chan *wagglepb.ObjectPieces), ctx: ctx}
			ids := make([]peer.ID, nodes)
			for i := range ids {
				ids[i] = peer.ID(fmt.Sprintf("node%d", i))
			}

			// A ring with chords: each node has 4 neighbors. No honest node has only withholding neighbors.
			withholds := make(map[int]bool)
			for _, i := range c.withhold {
				withholds[i] = true
			}

			backends := make([]*fakeBackend, nodes)
			for i, id := range ids {
				neighbors := []peer.ID{ids[(i+1)%nodes], ids[(i+nodes-1)%nodes], ids[(i+5)%nodes], ids[(i+nodes-5)%nodes]}
				backends[i] = newFakeBackend()
				cfg := c.cfg
				if withholds[i] {
					cfg.WithholdChunks = func() bool { return true }
				}
				e := New(cfg, &networkTransport{net: net, self: id, neighbors: neighbors}, backends[i])
				defer e.Close()
				net.engines[id] = e
			}

			f := newFixture(t, 10, 3, 200000)
			start := time.Now()
			_, err := net.engines[ids[0]].Publish(ctx, testTopic, f.signed)
			require.NoError(t, err)

			for i := 1; i < nodes; i++ {
				select {
				case got := <-backends[i].processed:
					require.DeepEqual(t, f.signed, got.Signed)
				case <-time.After(20 * time.Second):
					t.Fatalf("node %d did not get the aggregate", i)
				}
			}

			t.Logf("every node got the aggregate in %s", time.Since(start))
			for i := range backends {
				waitHeld(t, net.engines[ids[i]], f, allChunks)
				require.Equal(t, 0, len(backends[i].penalties()), "node %d penalized a peer", i)
			}
		})
	}
}
