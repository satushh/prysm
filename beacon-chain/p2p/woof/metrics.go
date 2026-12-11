package woof

import (
	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/promauto"
	wagglepb "github.com/sukunrt/go-waggle/pb"
	"google.golang.org/protobuf/proto"
)

// Kinds of messages, results of received chunks and events of aggregates, as the metrics label them.
const (
	kindChunk    = "chunk"    // A message with a chunk, and the header when it goes along.
	kindAnnounce = "announce" // A have without a request.
	kindRequest  = "request"  // A have with a request.

	chunkKept      = "kept"      // A new chunk, received before the proof was rebuilt.
	chunkSurplus   = "surplus"   // A new chunk, received after the proof was rebuilt.
	chunkDuplicate = "duplicate" // A chunk the node holds.

	aggregatePublished = "published" // An aggregate of the node, handed to the engine.
	aggregateRebuilt   = "rebuilt"   // An aggregate whose proof was rebuilt from its chunks.
	aggregateInvalid   = "invalid"   // An aggregate whose chunks do not rebuild a proof.
)

var (
	messagesSent = promauto.NewCounterVec(prometheus.CounterOpts{
		Name: "woof_messages_sent_total",
		Help: "WOOF messages handed to Waggle, by kind: chunk, announce or request.",
	}, []string{"kind"})
	messageBytesSent = promauto.NewCounterVec(prometheus.CounterOpts{
		Name: "woof_message_bytes_sent_total",
		Help: "Bytes of the WOOF messages handed to Waggle, as encoded, by kind.",
	}, []string{"kind"})
	messagesReceived = promauto.NewCounterVec(prometheus.CounterOpts{
		Name: "woof_messages_received_total",
		Help: "Well-formed WOOF messages received from Waggle, by kind: chunk, announce or request.",
	}, []string{"kind"})
	messageBytesReceived = promauto.NewCounterVec(prometheus.CounterOpts{
		Name: "woof_message_bytes_received_total",
		Help: "Bytes of the well-formed WOOF messages received from Waggle, as encoded, by kind.",
	}, []string{"kind"})
	chunksReceived = promauto.NewCounterVec(prometheus.CounterOpts{
		Name: "woof_chunks_received_total",
		Help: "Valid proof chunks received, by result: kept, surplus (new, after the proof was rebuilt) or duplicate.",
	}, []string{"result"})
	requestTimeouts = promauto.NewCounter(prometheus.CounterOpts{
		Name: "woof_request_timeouts_total",
		Help: "Requested proof chunks that the peer did not send in time.",
	})
	aggregateEvents = promauto.NewCounterVec(prometheus.CounterOpts{
		Name: "woof_aggregates_total",
		Help: "Aggregates of the WOOF engine, by event: published, rebuilt or invalid.",
	}, []string{"event"})
)

// countSent counts msg, of kind kind, as sent.
func countSent(kind string, msg *wagglepb.ObjectPieces) {
	messagesSent.WithLabelValues(kind).Inc()
	messageBytesSent.WithLabelValues(kind).Add(float64(proto.Size(msg)))
}

// countReceived counts the well-formed raw, decoded as msg, as received.
func countReceived(msg *message, raw *wagglepb.ObjectPieces) {
	kind := kindAnnounce
	switch {
	case msg.piece != nil:
		kind = kindChunk
	case msg.metadata != nil && chunkSetOf(msg.metadata.Request) != 0:
		kind = kindRequest
	}

	messagesReceived.WithLabelValues(kind).Inc()
	messageBytesReceived.WithLabelValues(kind).Add(float64(proto.Size(raw)))
}
