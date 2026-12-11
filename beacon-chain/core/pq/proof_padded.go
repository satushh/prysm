package pq

import (
	"crypto/sha256"
	"encoding/binary"
	"math/rand/v2"

	"github.com/pkg/errors"
)

const (
	paddedLengthSize   = 4       // Size of the length of the signatures, which a padded proof starts with.
	maxPaddedProofSize = 1 << 20 // MAX_STARK_PROOF_SIZE of the mainnet preset.
)

// padded is a proof backend for experiments on the dissemination of proofs. A proof is the signatures in statement
// order, as with the concatenation backend, then pseudo-random bytes up to a fixed size: it has the size of a leanVM
// proof and compresses as badly, without the CPU time of a prover, so that one machine can run many nodes and
// committees. Every signature is verified.
type padded struct {
	size int
}

// NewPaddedBackend returns a backend whose proofs are size bytes long, or longer if their signatures need it.
func NewPaddedBackend(size int) (ProofBackend, error) {
	if size < paddedLengthSize || size > maxPaddedProofSize {
		return nil, errors.Errorf("padded proofs of %d bytes, want %d to %d", size, paddedLengthSize, maxPaddedProofSize)
	}

	return padded{size: size}, nil
}

// pad returns the proof of signatures: their length on 4 bytes, little-endian, the signatures, and the padding.
// The padding is derived from the signatures, so that every node pads a proof the same way.
func (p padded) pad(signatures []byte) []byte {
	proof := make([]byte, max(p.size, paddedLengthSize+len(signatures)))
	binary.LittleEndian.PutUint32(proof, uint32(len(signatures))) // #nosec G115 -- the signatures of a slot are far below 4 GiB
	n := copy(proof[paddedLengthSize:], signatures)
	_, _ = rand.NewChaCha8(sha256.Sum256(signatures)).Read(proof[paddedLengthSize+n:]) // Read never fails.
	return proof
}

// unpad returns the signatures of a padded proof.
func unpad(proof []byte) ([]byte, error) {
	if len(proof) < paddedLengthSize {
		return nil, errors.Wrap(ErrInvalidAttestationProof, "padded proof is too short")
	}

	n := binary.LittleEndian.Uint32(proof)
	if uint64(n) > uint64(len(proof)-paddedLengthSize) {
		return nil, errors.Wrap(ErrInvalidAttestationProof, "padded proof is shorter than its signatures")
	}

	return proof[paddedLengthSize : paddedLengthSize+uint64(n)], nil
}

func (p padded) Prove(statements []Statement, signatures [][][]byte) ([]byte, error) {
	concatenated, err := concatenation{}.Prove(statements, signatures)
	if err != nil {
		return nil, err
	}

	return p.pad(concatenated), nil
}

func (p padded) Merge(children []ProofChild) ([]byte, error) {
	var merged []byte
	for _, c := range children {
		signatures, err := unpad(c.Proof)
		if err != nil {
			return nil, err
		}

		merged = append(merged, signatures...)
	}

	return p.pad(merged), nil
}

func (padded) Verify(statements []Statement, proof []byte) error {
	signatures, err := unpad(proof)
	if err != nil {
		return err
	}

	return concatenation{}.Verify(statements, signatures)
}

// Succinct returns true: the node packs and merges padded proofs as it does leanVM proofs.
func (padded) Succinct() bool { return true }
