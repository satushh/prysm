package pq

import (
	"bytes"
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"math/rand/v2"
	"testing"

	"github.com/OffchainLabs/prysm/v7/crypto/hash"
	"github.com/OffchainLabs/prysm/v7/encoding/ssz"
	ethpb "github.com/OffchainLabs/prysm/v7/proto/prysm/v1alpha1"
	"github.com/OffchainLabs/prysm/v7/testing/require"
)

// codeProofChunks turns the erasure coding on with k data chunks, until the end of the test.
func codeProofChunks(t *testing.T, k int) {
	t.Helper()
	require.NoError(t, SetProofChunkCoding(k))
	t.Cleanup(func() { require.NoError(t, SetProofChunkCoding(0)) })
}

// codeData returns the Reed-Solomon codeword of data, whose length is a multiple of k: k data chunks, then the parity.
func codeData(t *testing.T, data []byte, k int) [][]byte {
	t.Helper()
	require.Equal(t, 0, len(data)%k)

	size := len(data) / k
	chunks := make([][]byte, TotalProofChunks)
	for i := range chunks {
		chunks[i] = make([]byte, size)
		if i < k {
			copy(chunks[i], data[i*size:])
		}
	}

	enc, err := coder(k)
	require.NoError(t, err)
	require.NoError(t, enc.Encode(chunks))
	return chunks
}

// rootOfChunks returns the proof chunks root an aggregator would sign for chunks, whatever they are.
func rootOfChunks(chunks [][]byte) [32]byte {
	return proofChunkTree(chunks)[ProofChunkInclusionProofDepth][0]
}

// keepChunks returns chunks with only those of indices keep, the others missing.
func keepChunks(chunks [][]byte, keep []int) [][]byte {
	kept := make([][]byte, TotalProofChunks)
	for _, i := range keep {
		kept[i] = chunks[i]
	}

	return kept
}

// chunkSubsets returns sets of chunk indices a node can hold with k data chunks: the data chunks alone,
// as much parity as possible, every chunk, and random sets of k and more chunks.
func chunkSubsets(k int) map[string][]int {
	all := make([]int, TotalProofChunks)
	for i := range all {
		all[i] = i
	}

	rng := rand.New(rand.NewPCG(uint64(k), 8529))
	subsets := map[string][]int{
		"data chunks":   all[:k],
		"parity first":  all[TotalProofChunks-k:],
		"every chunk":   all,
		"random":        rng.Perm(TotalProofChunks)[:k],
		"other random":  rng.Perm(TotalProofChunks)[:k],
		"more than k":   rng.Perm(TotalProofChunks)[:min(k+5, TotalProofChunks)],
		"spread chunks": nil,
	}
	for i := range k {
		subsets["spread chunks"] = append(subsets["spread chunks"], i*TotalProofChunks/k)
	}

	return subsets
}

// TestSetProofChunkCoding checks the erasure coding parameters, and that the coding is off by default.
func TestSetProofChunkCoding(t *testing.T) {
	t.Run("off by default", func(t *testing.T) {
		require.Equal(t, 0, CodedDataChunks())
		require.Equal(t, TotalProofChunks, RequiredProofChunks())
		require.Equal(t, MaxProofChunkSize, ProofChunkSizeLimit())
	})

	t.Run("data chunks", func(t *testing.T) {
		limits := map[int]int{16: 65537, 32: 32769, 48: 21846, 63: 16645}
		for k, limit := range limits {
			codeProofChunks(t, k)
			require.Equal(t, k, CodedDataChunks())
			require.Equal(t, k, RequiredProofChunks())
			require.Equal(t, limit, ProofChunkSizeLimit())
			require.Equal(t, true, ProofChunkSizeLimit() <= MaxCodedProofChunkSize)
		}
	})

	t.Run("out of range", func(t *testing.T) {
		codeProofChunks(t, DefaultCodedDataChunks)
		for _, k := range []int{-1, 1, MinCodedDataChunks - 1, TotalProofChunks, 100} {
			require.NotNil(t, SetProofChunkCoding(k))
			require.Equal(t, DefaultCodedDataChunks, CodedDataChunks())
		}
	})

	t.Run("off again", func(t *testing.T) {
		require.NoError(t, SetProofChunkCoding(DefaultCodedDataChunks))
		require.NoError(t, SetProofChunkCoding(0))
		require.Equal(t, TotalProofChunks, RequiredProofChunks())
	})
}

// TestProofChunkCodingOff checks that without the erasure coding, the chunks, their messages and their root
// are those of the commit the coding was added to.
func TestProofChunkCodingOff(t *testing.T) {
	// Proof chunks root, and SHA-256 of the SSZ of the 64 ProofChunk messages, of testProof(size) before the coding existed.
	golden := []struct {
		size     int
		root     string
		messages string
	}{
		{0, "35603b6278eb5d320c99eeb68354d448493e1ab9857cb0bddb9f7fa72250a3a8", "ea3c69494b357291cf7e2b53d123b3fe000616c7711df3521bf7e396edd03bb4"},
		{1, "601fced23dad046e565a2846d320c03cc3940413f2e6f29725a4b5a019f9a9ec", "d20850271eca956614f766e6d28924956a69b5fd47fad2e88ecbc6e6af0650cd"},
		{65, "30001f221e4876b372a69180d996378b234a33367b40621bf9994cd24ee154fc", "a3efa75251838d0d2075222d1fa9c1f3a82fabd68b2101c6cd2d56b22160277a"},
		{200000, "62c8757880de7270560050732a1d50fedd8dcab9dc157b081ce2e4e494855785", "c5cb7744ecbda8e39bce31f0dd006b8ecdad3f965193afabfee88785aad4e0d2"},
		{200001, "814b6d80d676ff0fb451b463fde67273f631d9b4b67a3739e2de0ca166f3c677", "f30bc505252544bfb0f686921bb0e769eeace57a8c7b733d748e36a4378c379c"},
		{MaxStarkProofSize, "6d5976bfd3ac283d3c5d43e7e4bdd44ae62a7e4cd4c87c82bef45c27cd37e92d", "cd41abb43fcfddb9d1e3ece4afcc4a0bb775cf88725aaece394d22b807276356"},
	}

	check := func(t *testing.T) {
		for _, g := range golden {
			proof := testProof(g.size)
			root := ComputeProofChunksRoot(proof)
			require.Equal(t, g.root, hex.EncodeToString(root[:]))

			messages, messagesRoot := ComputeProofChunkMessages(proof)
			require.Equal(t, root, messagesRoot)
			digest := sha256.New()
			for _, msg := range messages {
				enc, err := msg.MarshalSSZ()
				require.NoError(t, err)
				_, err = digest.Write(enc)
				require.NoError(t, err)
			}
			require.Equal(t, g.messages, hex.EncodeToString(digest.Sum(nil)))

			rebuilt, err := ReconstructProof(ComputeProofChunks(proof), root)
			require.NoError(t, err)
			require.DeepEqual(t, proof, rebuilt)
		}
	}

	t.Run("never set", check)

	t.Run("set then unset", func(t *testing.T) {
		require.NoError(t, SetProofChunkCoding(DefaultCodedDataChunks))
		require.NoError(t, SetProofChunkCoding(0))
		check(t)
	})

	t.Run("coded chunks differ", func(t *testing.T) {
		codeProofChunks(t, DefaultCodedDataChunks)
		root := ComputeProofChunksRoot(testProof(200000))
		require.NotEqual(t, golden[3].root, hex.EncodeToString(root[:]))
	})

	t.Run("no coded proof without the coding", func(t *testing.T) {
		_, _, err := ReconstructCodedProof(ComputeProofChunks(testProof(1000)), ComputeProofChunksRoot(testProof(1000)))
		require.ErrorIs(t, err, ErrChunksNotCoded)
	})
}

// TestComputeCodedProofChunks checks the coded chunks of proofs: their layout, their root and their messages.
func TestComputeCodedProofChunks(t *testing.T) {
	for _, k := range []int{MinCodedDataChunks, DefaultCodedDataChunks, 48, MaxCodedDataChunks} {
		codeProofChunks(t, k)
		for _, size := range []int{0, 1, k - codedLengthSize, k - codedLengthSize + 1, 1000, 200000, 200001, MaxStarkProofSize} {
			proof := testProof(size)
			chunks := ComputeProofChunks(proof)
			require.Equal(t, TotalProofChunks, len(chunks))

			// Every chunk has the size that fits the length and the proof in k chunks.
			chunkSize := (codedLengthSize + size + k - 1) / k
			require.Equal(t, true, chunkSize >= 1 && chunkSize <= ProofChunkSizeLimit())
			for _, chunk := range chunks {
				require.Equal(t, chunkSize, len(chunk))
			}

			// The data chunks hold the length, the proof and zeros.
			data := bytes.Join(chunks[:k], nil)
			require.Equal(t, uint32(size), binary.LittleEndian.Uint32(data))
			require.DeepEqual(t, proof, data[codedLengthSize:codedLengthSize+size])
			require.DeepEqual(t, make([]byte, len(data)-codedLengthSize-size), data[codedLengthSize+size:])

			// The parity chunks are those of the Reed-Solomon code over the data chunks.
			require.DeepEqual(t, codeData(t, data, k), chunks)

			// The root is the hash tree root of the hashes of the 64 coded chunks.
			leaves := make([][32]byte, 0, TotalProofChunks)
			for _, chunk := range chunks {
				leaves = append(leaves, hash.Hash(chunk))
			}
			root := ComputeProofChunksRoot(proof)
			require.Equal(t, ssz.MerkleizeVector(leaves, TotalProofChunks), root)

			// The messages verify, and round-trip through SSZ, up to the largest coded chunk.
			messages, messagesRoot := ComputeProofChunkMessages(proof)
			require.Equal(t, root, messagesRoot)
			for i, msg := range messages {
				require.DeepEqual(t, chunks[i], msg.Chunk)
				require.NoError(t, VerifyProofChunk(msg, root))

				enc, err := msg.MarshalSSZ()
				require.NoError(t, err)
				decoded := &ethpb.ProofChunk{}
				require.NoError(t, decoded.UnmarshalSSZ(enc))
				require.NoError(t, VerifyProofChunk(decoded, root))
			}
		}
	}
}

// TestVerifyCodedProofChunk checks the size bounds of coded chunks.
func TestVerifyCodedProofChunk(t *testing.T) {
	codeProofChunks(t, DefaultCodedDataChunks)
	messages, root := ComputeProofChunkMessages(testProof(200000))

	t.Run("larger than a plain chunk", func(t *testing.T) {
		big, bigRoot := ComputeProofChunkMessages(testProof(MaxStarkProofSize))
		require.Equal(t, true, len(big[0].Chunk) > MaxProofChunkSize)
		require.NoError(t, VerifyProofChunk(big[0], bigRoot))
	})

	t.Run("oversized chunk", func(t *testing.T) {
		c := &ethpb.ProofChunk{Index: messages[6].Index, Chunk: make([]byte, ProofChunkSizeLimit()+1), ChunkInclusionProof: messages[6].ChunkInclusionProof}
		require.ErrorIs(t, VerifyProofChunk(c, root), ErrInvalidChunk)
	})

	t.Run("empty chunk", func(t *testing.T) {
		// The aggregator commits to an empty chunk: its inclusion proof is valid, but it is no coded chunk.
		chunks := ComputeProofChunks(testProof(200000))
		chunks[6] = nil
		layers := proofChunkTree(chunks)
		branch := make([][]byte, ProofChunkInclusionProofDepth)
		for depth := range branch {
			sibling := layers[depth][(6>>depth)^1]
			branch[depth] = sibling[:]
		}

		c := &ethpb.ProofChunk{Index: []byte{6}, ChunkInclusionProof: branch}
		require.ErrorIs(t, VerifyProofChunk(c, layers[ProofChunkInclusionProofDepth][0]), ErrInvalidChunk)
	})
}

// TestReconstructCodedProof checks that any k of the 64 coded chunks rebuild the proof, and that chunks
// which are not the coding of a proof are rejected whatever chunks a node holds.
func TestReconstructCodedProof(t *testing.T) {
	t.Run("any k chunks rebuild the proof", func(t *testing.T) {
		for _, k := range []int{MinCodedDataChunks, DefaultCodedDataChunks, 48, MaxCodedDataChunks} {
			codeProofChunks(t, k)
			for _, size := range []int{0, 1, 1000, 200000, MaxStarkProofSize} {
				proof := testProof(size)
				chunks := ComputeProofChunks(proof)
				wantMessages, root := ComputeProofChunkMessages(proof)
				for name, keep := range chunkSubsets(k) {
					got, messages, err := ReconstructCodedProof(keepChunks(chunks, keep), root)
					require.NoError(t, err, "k=%d size=%d %s", k, size, name)
					require.DeepEqual(t, proof, got)
					require.DeepEqual(t, wantMessages, messages)

					got, err = ReconstructProof(keepChunks(chunks, keep), root)
					require.NoError(t, err)
					require.DeepEqual(t, proof, got)
				}
			}
		}
	})

	t.Run("every set of k chunks out of k+2", func(t *testing.T) {
		// With 62 chunks missing but k+2, every way to lose two more still rebuilds the proof.
		const k = DefaultCodedDataChunks
		codeProofChunks(t, k)
		proof := testProof(5000)
		chunks := ComputeProofChunks(proof)
		root := ComputeProofChunksRoot(proof)
		held := rand.New(rand.NewPCG(1, 2)).Perm(TotalProofChunks)[:k+2]
		for a := range held {
			for b := a + 1; b < len(held); b++ {
				keep := make([]int, 0, k)
				for i, index := range held {
					if i != a && i != b {
						keep = append(keep, index)
					}
				}

				got, err := ReconstructProof(keepChunks(chunks, keep), root)
				require.NoError(t, err)
				require.DeepEqual(t, proof, got)
			}
		}
	})

	t.Run("too few chunks", func(t *testing.T) {
		codeProofChunks(t, DefaultCodedDataChunks)
		proof := testProof(1000)
		chunks := ComputeProofChunks(proof)
		_, _, err := ReconstructCodedProof(keepChunks(chunks, chunkSubsets(DefaultCodedDataChunks)["random"][:DefaultCodedDataChunks-1]), ComputeProofChunksRoot(proof))
		require.ErrorIs(t, err, ErrInvalidChunk)
	})

	t.Run("wrong chunk count", func(t *testing.T) {
		codeProofChunks(t, DefaultCodedDataChunks)
		proof := testProof(1000)
		_, _, err := ReconstructCodedProof(ComputeProofChunks(proof)[:63], ComputeProofChunksRoot(proof))
		require.ErrorIs(t, err, ErrInvalidChunk)
	})

	t.Run("other root", func(t *testing.T) {
		codeProofChunks(t, DefaultCodedDataChunks)
		proof := testProof(1000)
		_, _, err := ReconstructCodedProof(ComputeProofChunks(proof), ComputeProofChunksRoot(proof[:999]))
		require.ErrorIs(t, err, ErrProofChunksRootMismatch)
	})

	// An aggregator signs the root of 64 chunks that are not the coding of a proof. Each chunk verifies against
	// that root, so nodes accept and forward them. Every node must then reject the aggregate, whatever chunks it holds:
	// were some to rebuild a proof and others not, they would disagree on the aggregate.
	t.Run("inconsistent coding", func(t *testing.T) {
		const k = DefaultCodedDataChunks
		codeProofChunks(t, k)

		proof := testProof(1000)
		honest := ComputeProofChunks(proof)
		size := len(honest[0])
		data := bytes.Join(honest[:k], nil)
		require.Equal(t, true, len(data) > codedLengthSize+len(proof), "the proof leaves padding")

		clone := func(chunks [][]byte) [][]byte {
			cloned := make([][]byte, len(chunks))
			for i, chunk := range chunks {
				cloned[i] = bytes.Clone(chunk)
			}
			return cloned
		}

		withLength := func(length uint32) []byte {
			changed := bytes.Clone(data)
			binary.LittleEndian.PutUint32(changed, length)
			return changed
		}

		cases := map[string][][]byte{}

		// A parity chunk that is not the parity of the data.
		cases["wrong parity chunk"] = clone(honest)
		cases["wrong parity chunk"][40][0] ^= 1

		// A data chunk changed after the parity was computed.
		cases["wrong data chunk"] = clone(honest)
		cases["wrong data chunk"][3][size-1] ^= 1

		// A valid codeword, whose padding is not zero.
		padded := bytes.Clone(data)
		padded[len(padded)-1] = 1
		cases["padding not zero"] = codeData(t, padded, k)

		// A valid codeword, whose length leaves out the end of the proof: what follows is not zero.
		cases["length too short"] = codeData(t, withLength(uint32(len(proof)-1)), k)

		// A valid codeword, whose length is beyond the data.
		cases["length beyond the data"] = codeData(t, withLength(uint32(len(data))), k)

		// A valid codeword, whose length is beyond the largest proof.
		cases["length beyond the largest proof"] = codeData(t, withLength(MaxStarkProofSize+1), k)

		// A valid codeword of the same data, in chunks larger than the coding gives.
		wide := make([]byte, k*(size+1))
		copy(wide, data[:codedLengthSize+len(proof)])
		cases["chunks too large"] = codeData(t, wide, k)

		// The plain chunks of EIP-8529, without coding.
		require.NoError(t, SetProofChunkCoding(0))
		cases["plain chunks"] = clone(ComputeProofChunks(testProof(200000)))
		require.NoError(t, SetProofChunkCoding(k))

		// Chunks of different sizes.
		cases["chunk sizes differ"] = clone(honest)
		for i := 0; i < TotalProofChunks; i += 2 {
			cases["chunk sizes differ"][i] = append(cases["chunk sizes differ"][i], 0)
		}

		// A valid codeword, in chunks above the size limit.
		oversized := make([]byte, k*(ProofChunkSizeLimit()+1))
		binary.LittleEndian.PutUint32(oversized, 1000)
		cases["chunks above the limit"] = codeData(t, oversized, k)

		for name, chunks := range cases {
			t.Run(name, func(t *testing.T) {
				root := rootOfChunks(chunks)
				for subset, keep := range chunkSubsets(k) {
					got, messages, err := ReconstructCodedProof(keepChunks(chunks, keep), root)
					require.NotNil(t, err, "rebuilt a proof from %s", subset)
					require.Equal(t, true, bytes.Equal(got, nil) && messages == nil)

					_, err = ReconstructProof(keepChunks(chunks, keep), root)
					require.NotNil(t, err)
				}
			})
		}

		// The honest chunks pass the same checks.
		t.Run("honest", func(t *testing.T) {
			for _, keep := range chunkSubsets(k) {
				got, _, err := ReconstructCodedProof(keepChunks(honest, keep), rootOfChunks(honest))
				require.NoError(t, err)
				require.DeepEqual(t, proof, got)
			}
		})

		// A length that runs one byte into the padding is the coding of another proof, one zero byte longer.
		t.Run("the length is part of the coding", func(t *testing.T) {
			longer := codeData(t, withLength(uint32(len(proof)+1)), k)
			for _, keep := range chunkSubsets(k) {
				got, _, err := ReconstructCodedProof(keepChunks(longer, keep), rootOfChunks(longer))
				require.NoError(t, err)
				require.DeepEqual(t, append(bytes.Clone(proof), 0), got)
			}
		})
	})
}
