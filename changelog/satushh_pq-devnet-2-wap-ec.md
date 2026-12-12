### Added

- PQ: add `--woof-ec` and `--woof-ec-data-chunks` to the beacon node and the validator client, to erasure code the proof chunks of EIP-8529 aggregates so that any `--woof-ec-data-chunks` of the 64 chunks rebuild a proof. Off by default: without it, chunks, roots and messages are unchanged.
- PQ: add the `woof_*` counters of the WOOF engine (messages and bytes by kind, chunks received, request timeouts, aggregates) and `pq_proof_chunk_coding_duration_seconds`.

### Ignored

- Add the `ec-experiment` harness and report, and the hidden debug flags it uses (`--woof-debug-withhold-chunks`, `--woof-debug-withhold-from-slot`, `--woof-ec-request-surplus`, `--woof-max-requests-per-peer`, `--woof-announce-peers`, `--woof-push-phase`, `--woof-request-delay`, `--pq-debug-padded-proofs`, `--pq-debug-publish-covered-aggregates`).
