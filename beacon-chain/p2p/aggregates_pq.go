package p2p

import (
	"context"
	"errors"
	"fmt"
	"sync"
	"time"

	"github.com/OffchainLabs/prysm/v7/beacon-chain/p2p/woof"
	"github.com/OffchainLabs/prysm/v7/consensus-types/primitives"
	pqtel "github.com/OffchainLabs/prysm/v7/monitoring/telemetry/pq"
	ethpb "github.com/OffchainLabs/prysm/v7/proto/prysm/v1alpha1"
	"github.com/OffchainLabs/prysm/v7/time/slots"
	"github.com/libp2p/go-libp2p/core/peer"
)

var errNoAggregateBackend = fmt.Errorf("%w: no aggregate backend registered", woof.ErrIgnore)

type (
	// woofBackend is the woof.Backend of the service. It forwards the checks to the registered woof.Validator,
	// and penalizes peers through the bad responses scorer.
	woofBackend struct {
		s       *Service
		mu      sync.RWMutex
		backend woof.Validator
	}
)

// startAggregateDissemination starts go-waggle on the host, and the WOOF engine of EIP-8529 aggregates over it.
func (s *Service) startAggregateDissemination() error {
	transport, err := newWaggleTransport(s.host)
	if err != nil {
		return fmt.Errorf("start waggle: %w", err)
	}

	s.waggle = transport
	s.woofBackend = &woofBackend{s: s}
	cfg := woof.DefaultConfig()
	cfg.RequestSurplus = s.cfg.WoofRequestSurplus
	if s.cfg.WoofMaxRequests > 0 {
		cfg.MaxRequestsPerPeer = s.cfg.WoofMaxRequests
	}

	// Experiments: the announce cap of the EIP, and the push profile on this branch.
	cfg.AnnouncePeers = s.cfg.WoofAnnouncePeers
	if s.cfg.WoofPushPhase > 0 {
		cfg.PushPhase = s.cfg.WoofPushPhase
	}

	if s.cfg.WoofRequestDelay > 0 {
		cfg.RequestDelay = s.cfg.WoofRequestDelay
	}

	// Debug: the node withholds chunks from the start of a slot, which is known once the chain has a genesis time.
	if s.cfg.WoofWithholdChunks {
		cfg.WithholdChunks = func() bool {
			from := s.woofWithholdFrom.Load()
			return from != 0 && time.Now().UnixNano() >= from
		}
	}

	pqtel.DeclareWaggle(cfg.PushPhase, cfg.RequestDelay)
	s.woof = woof.New(cfg, transport, s.woofBackend)
	return nil
}

// scheduleChunkWithholding sets the time from which the node withholds chunks, with the debug mode on.
// It is called once the genesis time is known.
func (s *Service) scheduleChunkWithholding() {
	if !s.cfg.WoofWithholdChunks {
		return
	}

	start, err := slots.StartTime(s.genesisTime, primitives.Slot(s.cfg.WoofWithholdFromSlot))
	if err != nil {
		log.WithError(err).Error("Could not schedule the withholding of proof chunks")
		return
	}

	s.woofWithholdFrom.Store(start.UnixNano())
	log.WithField("fromSlot", s.cfg.WoofWithholdFromSlot).Warn("Debug: withholding the proof chunks of the aggregates of other nodes")
}

// stopAggregateDissemination stops the WOOF engine and go-waggle.
func (s *Service) stopAggregateDissemination() {
	if s.woof != nil {
		s.woof.Close()
	}

	if s.waggle != nil {
		s.waggle.close()
	}
}

// RegisterAggregateBackend sets the backend of the EIP-8529 aggregates. Messages are ignored until it is set.
func (s *Service) RegisterAggregateBackend(backend woof.Validator) {
	s.woofBackend.mu.Lock()
	defer s.woofBackend.mu.Unlock()

	s.woofBackend.backend = backend
}

// SubscribeAggregates subscribes to the Waggle topic of EIP-8529 aggregates.
func (s *Service) SubscribeAggregates(topic string) error {
	if err := s.waggle.subscribe(topic, s.woof); err != nil {
		return fmt.Errorf("subscribe to %s: %w", topic, err)
	}

	return nil
}

// UnsubscribeAggregates unsubscribes from the Waggle topic of EIP-8529 aggregates.
func (s *Service) UnsubscribeAggregates(topic string) error {
	s.waggle.unsubscribe(topic)

	return nil
}

// broadcastAggregatePQ disseminates the aggregate of the node over WOOF, on the Waggle topic of topic.
// An aggregate the node already tracks, received from its peers, is not disseminated again.
func (s *Service) broadcastAggregatePQ(ctx context.Context, signed *ethpb.SignedAggregateAttestationAndProofPQ, topic string) error {
	topic += s.Encoding().ProtocolSuffix()
	ctx, publish := pqtel.WithPublish(ctx)
	publish.Before(topic, nil, 0)

	id, err := s.woof.Publish(ctx, topic, signed)
	publish.After(err)
	native := ""
	switch {
	case errors.Is(err, woof.ErrAlreadyTracked):
		native = pqtel.WoofStale
	case errors.Is(err, woof.ErrClosed):
		native = pqtel.WoofShutdown
	case err != nil && ctx.Err() != nil:
		native = pqtel.WoofUnresolved
	}

	pqtel.WoofPublished(ctx, publish, signed, id, native)
	if err != nil && native != pqtel.WoofStale {
		return fmt.Errorf("publish aggregate: %w", err)
	}

	return nil
}

// registered returns the registered backend, nil if none.
func (b *woofBackend) registered() woof.Validator {
	b.mu.RLock()
	defer b.mu.RUnlock()
	return b.backend
}

// ValidateAggregateID forwards to the registered backend.
func (b *woofBackend) ValidateAggregateID(ctx context.Context, topic string, id *ethpb.AggregateID) error {
	backend := b.registered()
	if backend == nil {
		return errNoAggregateBackend
	}

	return backend.ValidateAggregateID(ctx, topic, id)
}

// ValidateHeader forwards to the registered backend.
func (b *woofBackend) ValidateHeader(ctx context.Context, header *ethpb.SignedAggregateHeaderPQ) error {
	backend := b.registered()
	if backend == nil {
		return errNoAggregateBackend
	}

	return backend.ValidateHeader(ctx, header)
}

// TrackingEnd forwards to the registered backend. Without one, every tracking window has ended.
func (b *woofBackend) TrackingEnd(slot primitives.Slot) time.Time {
	backend := b.registered()
	if backend == nil {
		return time.Time{}
	}

	return backend.TrackingEnd(slot)
}

// ProcessAggregate forwards to the registered backend.
func (b *woofBackend) ProcessAggregate(ctx context.Context, aggregate *woof.Aggregate) error {
	backend := b.registered()
	if backend == nil {
		return errNoAggregateBackend
	}

	return backend.ProcessAggregate(ctx, aggregate)
}

// Penalize counts a bad response of peer p.
func (b *woofBackend) Penalize(p peer.ID, err error) {
	log.WithError(err).WithField("peer", p).Debug("Penalizing peer for an invalid WOOF message")
	b.s.peers.Scorers().BadResponsesScorer().Increment(p)
}
