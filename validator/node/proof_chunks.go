package node

import (
	"fmt"

	"github.com/OffchainLabs/prysm/v7/beacon-chain/core/pq"
	"github.com/OffchainLabs/prysm/v7/cmd"
	"github.com/urfave/cli/v2"
)

// configureProofChunkCoding turns on the erasure coding of the proof chunks of aggregates, with --woof-ec.
// An aggregator signs the header of its aggregate, which holds the root of the chunks of its proof:
// the validator client must compute the chunks as the beacon nodes do.
func configureProofChunkCoding(cliCtx *cli.Context) error {
	if !cliCtx.Bool(cmd.WoofECFlag.Name) {
		return nil
	}

	dataChunks := cliCtx.Int(cmd.WoofECDataChunksFlag.Name)
	if dataChunks == 0 {
		return fmt.Errorf("--%s must not be zero", cmd.WoofECDataChunksFlag.Name)
	}

	if err := pq.SetProofChunkCoding(dataChunks); err != nil {
		return fmt.Errorf("--%s: %w", cmd.WoofECDataChunksFlag.Name, err)
	}

	log.WithField("dataChunks", dataChunks).Warn("Erasure coding the proof chunks of aggregates, as every beacon node and validator client of the network must")
	return nil
}
