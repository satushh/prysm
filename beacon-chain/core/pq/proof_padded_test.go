package pq

import (
	"testing"

	"github.com/OffchainLabs/prysm/v7/testing/require"
	"github.com/golang/snappy"
	leanpq "leanvm.org/go"
)

// TestPaddedBackend checks the proofs of the padded backend: their size, that they verify the signatures they hold,
// and that they merge.
func TestPaddedBackend(t *testing.T) {
	const (
		size      = 200_000
		leafIndex = uint32(70_000)
	)

	// statement returns a statement of two signers over message, with their signatures.
	statement := func(t *testing.T, seed byte, message [32]byte) (Statement, [][]byte) {
		st := Statement{LeafIndex: leafIndex, Message: message}
		var signatures [][]byte
		for i := range byte(2) {
			key, err := leanpq.XmssSecretKeyFromSeed([32]byte{seed, i})
			require.NoError(t, err)
			defer key.Close()

			pubkey, err := key.PublicKey()
			require.NoError(t, err)
			signature, err := key.Sign(message, leafIndex)
			require.NoError(t, err)
			st.Pubkeys = append(st.Pubkeys, pubkey[:])
			signatures = append(signatures, signature[:])
		}

		return st, signatures
	}

	backend, err := NewPaddedBackend(size)
	require.NoError(t, err)
	first, firstSignatures := statement(t, 1, [32]byte{0x0a})
	second, secondSignatures := statement(t, 2, [32]byte{0x0b})
	proof, err := backend.Prove([]Statement{first}, [][][]byte{firstSignatures})
	require.NoError(t, err)

	t.Run("size and compression", func(t *testing.T) {
		require.Equal(t, size, len(proof))
		require.Equal(t, true, len(snappy.Encode(nil, proof)) > size*95/100)

		again, err := backend.Prove([]Statement{first}, [][][]byte{firstSignatures})
		require.NoError(t, err)
		require.DeepEqual(t, proof, again)
	})

	t.Run("verifies its signatures", func(t *testing.T) {
		require.NoError(t, backend.Verify([]Statement{first}, proof))
		require.ErrorIs(t, backend.Verify([]Statement{second}, proof), ErrInvalidAttestationProof)

		tampered := append([]byte{}, proof...)
		tampered[paddedLengthSize+100] ^= 1
		require.ErrorIs(t, backend.Verify([]Statement{first}, tampered), ErrInvalidAttestationProof)
	})

	t.Run("malformed proofs", func(t *testing.T) {
		require.ErrorIs(t, backend.Verify([]Statement{first}, proof[:2]), ErrInvalidAttestationProof)

		long := append([]byte{}, proof...)
		long[3] = 0xff
		require.ErrorIs(t, backend.Verify([]Statement{first}, long), ErrInvalidAttestationProof)
	})

	t.Run("merges", func(t *testing.T) {
		other, err := backend.Prove([]Statement{second}, [][][]byte{secondSignatures})
		require.NoError(t, err)
		merged, err := backend.Merge([]ProofChild{{Statements: []Statement{first}, Proof: proof}, {Statements: []Statement{second}, Proof: other}})
		require.NoError(t, err)
		require.Equal(t, size, len(merged))
		require.NoError(t, backend.Verify([]Statement{first, second}, merged))
	})

	t.Run("grows with the signatures beyond its size", func(t *testing.T) {
		small, err := NewPaddedBackend(1000)
		require.NoError(t, err)
		grown, err := small.Prove([]Statement{first}, [][][]byte{firstSignatures})
		require.NoError(t, err)
		require.Equal(t, paddedLengthSize+2*XMSSSignatureLength, len(grown))
		require.NoError(t, small.Verify([]Statement{first}, grown))
	})

	t.Run("sizes out of range", func(t *testing.T) {
		_, err := NewPaddedBackend(maxPaddedProofSize + 1)
		require.NotNil(t, err)
		_, err = NewPaddedBackend(1)
		require.NotNil(t, err)
	})
}
