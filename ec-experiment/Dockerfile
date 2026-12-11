# syntax=docker/dockerfile:1
#
# Image of the EC experiment: the same `go build` as the Dockerfile at the root of the repository, on a Debian
# base. ethereum-package@pq starts the beacon node with `sh -c "exec /beacon-chain ..."`, and the validator
# client through the image entrypoint, which the distroless image of the root Dockerfile cannot do.
#
#   docker build -f ec-experiment/Dockerfile --target beacon-chain -t prysm-ec-bn:<arm> <source tree>
#   docker build -f ec-experiment/Dockerfile --target validator    -t prysm-ec-vc:<arm> <source tree>

FROM golang:1.26.10-bookworm AS build
ARG TAG=ec-experiment
WORKDIR /src
COPY . .
RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build \
  CGO_ENABLED=1 CGO_CFLAGS="-D__BLST_PORTABLE__" \
  go build -ldflags "-X github.com/OffchainLabs/prysm/v7/runtime/version.gitTag=$TAG" -o /out/beacon-chain ./cmd/beacon-chain && \
  CGO_ENABLED=1 CGO_CFLAGS="-D__BLST_PORTABLE__" \
  go build -ldflags "-X github.com/OffchainLabs/prysm/v7/runtime/version.gitTag=$TAG" -o /out/validator ./cmd/validator

FROM debian:bookworm-slim AS beacon-chain
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates
COPY --from=build /out/beacon-chain /beacon-chain
ENTRYPOINT ["/beacon-chain"]

FROM debian:bookworm-slim AS validator
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates
COPY --from=build /out/validator /validator
ENTRYPOINT ["/validator"]
