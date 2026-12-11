package pq

import (
	"encoding/binary"
	"errors"
	"fmt"
	"sync"
	"sync/atomic"
	"time"

	ethpb "github.com/OffchainLabs/prysm/v7/proto/prysm/v1alpha1"
	"github.com/klauspost/reedsolomon"
)

// Erasure coding of the chunks of a proof: an experiment on top of EIP-8529, off by default.
// The proof is Reed-Solomon coded into TotalProofChunks chunks, of which any CodedDataChunks rebuild it.
// The number of chunks does not change, so neither do the chunk bitvectors nor the inclusion proofs.

const (
	DefaultCodedDataChunks = 32                   // Default number of data chunks of the erasure coding.
	MinCodedDataChunks     = 16                   // With fewer data chunks, a chunk of the largest proof exceeds MaxCodedProofChunkSize.
	MaxCodedDataChunks     = TotalProofChunks - 1 // At least one parity chunk.
	MaxCodedProofChunkSize = 1 << 17              // SSZ limit of the chunk of a ProofChunk, above the largest coded chunk.
	codedLengthSize        = 4                    // Size of the proof length, which the coded data starts with.
)

var (
	// ErrChunksNotCoded is returned when coded chunks are asked for while the chunks are not erasure coded.
	ErrChunksNotCoded = errors.New("proof chunks are not erasure coded")

	codedDataChunks atomic.Int32 // Data chunks of the erasure coding, 0 if the chunks are not coded.
	coders          sync.Map     // Reed-Solomon coder, by number of data chunks.
)

// SetProofChunkCoding sets how the chunks of proofs are computed: erasure coded with dataChunks data chunks out of
// TotalProofChunks, or as the plain chunks of EIP-8529 if dataChunks is 0.
// The coding changes the proof chunks root an aggregator signs: every beacon node and validator client of a network
// must use the same one. It is set at startup, before any chunk is computed.
func SetProofChunkCoding(dataChunks int) error {
	if dataChunks == 0 {
		codedDataChunks.Store(0)
		return nil
	}

	if dataChunks < MinCodedDataChunks || dataChunks > MaxCodedDataChunks {
		return fmt.Errorf("%d data chunks, want %d to %d", dataChunks, MinCodedDataChunks, MaxCodedDataChunks)
	}

	if _, err := coder(dataChunks); err != nil {
		return fmt.Errorf("reed-solomon coder: %w", err)
	}

	codedDataChunks.Store(int32(dataChunks)) // #nosec G115 -- dataChunks is below TotalProofChunks
	return nil
}

// CodedDataChunks returns the number of data chunks of the erasure coding, 0 if the chunks are not coded.
func CodedDataChunks() int {
	return int(codedDataChunks.Load())
}

// RequiredProofChunks returns the number of chunks that rebuild a proof: every chunk, or the data chunks
// of the erasure coding.
func RequiredProofChunks() int {
	if k := CodedDataChunks(); k != 0 {
		return k
	}

	return TotalProofChunks
}

// ProofChunkSizeLimit returns the maximum size of a chunk: MaxProofChunkSize, or the size of a coded chunk
// of the largest proof.
func ProofChunkSizeLimit() int {
	if k := CodedDataChunks(); k != 0 {
		return codedChunkSize(MaxStarkProofSize, k)
	}

	return MaxProofChunkSize
}

// codedChunkSize returns the size of the coded chunks of a proof of proofSize bytes, with k data chunks.
func codedChunkSize(proofSize, k int) int {
	return (codedLengthSize + proofSize + k - 1) / k
}

// coder returns the systematic Reed-Solomon coder of k data chunks and TotalProofChunks-k parity chunks.
// It runs on the calling goroutine: the time of a call is the CPU time it takes.
func coder(k int) (reedsolomon.Encoder, error) {
	if enc, ok := coders.Load(k); ok {
		return enc.(reedsolomon.Encoder), nil
	}

	enc, err := reedsolomon.New(k, TotalProofChunks-k, reedsolomon.WithMaxGoroutines(1))
	if err != nil {
		return nil, err
	}

	coders.Store(k, enc)
	return enc, nil
}

// computeCodedProofChunks returns the TotalProofChunks coded chunks of a proof, all of the same size.
// The first k are the data: the length of the proof on 4 bytes, little-endian, then the proof, then zeros.
// The others are the parity of a systematic Reed-Solomon code over the data chunks.
func computeCodedProofChunks(proof []byte, k int) [][]byte {
	start := time.Now()
	size := codedChunkSize(len(proof), k)
	buf := make([]byte, TotalProofChunks*size)
	binary.LittleEndian.PutUint32(buf, uint32(len(proof))) // #nosec G115 -- a proof is at most MaxStarkProofSize bytes
	copy(buf[codedLengthSize:], proof)

	chunks := make([][]byte, TotalProofChunks)
	for i := range chunks {
		chunks[i] = buf[i*size : (i+1)*size : (i+1)*size]
	}

	enc, err := coder(k)
	if err == nil {
		err = enc.Encode(chunks)
	}

	if err != nil {
		panic(err) // lint:nopanic -- Never returns an error: k was checked when set, and the chunks have one non-zero size.
	}

	chunkCodingDuration.WithLabelValues("encode").Observe(time.Since(start).Seconds())
	return chunks
}

// ReconstructCodedProof rebuilds a proof from CodedDataChunks or more of its coded chunks, the missing ones being empty,
// and returns it with the message of each of its TotalProofChunks chunks.
// It decodes the proof from the first CodedDataChunks chunks held, codes it again, and checks the result against
// proofChunksRoot. The chunks the aggregator committed to are then the coding of that proof, so every node rebuilds
// the same proof whatever chunks it holds. An aggregator that committed to anything else is rejected by every node.
func ReconstructCodedProof(chunks [][]byte, proofChunksRoot [32]byte) ([]byte, []*ethpb.ProofChunk, error) {
	k := CodedDataChunks()
	if k == 0 {
		return nil, nil, ErrChunksNotCoded
	}

	if len(chunks) != TotalProofChunks {
		return nil, nil, fmt.Errorf("reconstruct proof from %d chunks, want %d: %w", len(chunks), TotalProofChunks, ErrInvalidChunk)
	}

	start := time.Now()
	shards := make([][]byte, TotalProofChunks)
	held, size := 0, 0
	for i, chunk := range chunks {
		if len(chunk) == 0 || held == k {
			continue
		}

		if held == 0 {
			size = len(chunk)
		}

		if len(chunk) != size {
			return nil, nil, fmt.Errorf("chunk %d has %d bytes, the chunks before it %d: %w", i, len(chunk), size, ErrInvalidChunk)
		}

		shards[i] = chunk
		held++
	}

	if held < k {
		return nil, nil, fmt.Errorf("reconstruct proof from %d coded chunks, want %d: %w", held, k, ErrInvalidChunk)
	}

	if limit := codedChunkSize(MaxStarkProofSize, k); size > limit {
		return nil, nil, fmt.Errorf("coded chunks of %d bytes, limit %d: %w", size, limit, ErrInvalidChunk)
	}

	enc, err := coder(k)
	if err != nil {
		return nil, nil, fmt.Errorf("reed-solomon coder: %w", err)
	}

	if err := enc.ReconstructData(shards); err != nil {
		return nil, nil, fmt.Errorf("decode the coded chunks: %v: %w", err, ErrInvalidChunk)
	}

	chunkCodingDuration.WithLabelValues("decode").Observe(time.Since(start).Seconds())

	data := make([]byte, 0, k*size)
	for _, shard := range shards[:k] {
		data = append(data, shard...)
	}

	// The length is compared unsigned: it comes from the chunks, and may be anything.
	length := binary.LittleEndian.Uint32(data)
	if uint64(length) > MaxStarkProofSize || uint64(length) > uint64(len(data)-codedLengthSize) {
		return nil, nil, fmt.Errorf("coded proof of %d bytes in %d bytes of data: %w", length, len(data), ErrInvalidChunk)
	}

	// The check rejects chunks that are not the coding of the proof: a parity chunk that does not match the data,
	// padding that is not zero, or chunks of another size than computeCodedProofChunks gives.
	proof := data[codedLengthSize : codedLengthSize+length]
	messages, root := ComputeProofChunkMessages(proof)
	if root != proofChunksRoot {
		return nil, nil, ErrProofChunksRootMismatch
	}

	return proof, messages, nil
}
