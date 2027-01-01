#!/usr/bin/env bash
# Create the FlareSolverr container publish.sh uses: this host only, capped memory, pinned image.
# Replace an existing one with: docker rm -f gas-dashboard-flaresolverr && scripts/flaresolverr.sh
set -euo pipefail
exec docker run -d --name gas-dashboard-flaresolverr --restart unless-stopped \
  -p 127.0.0.1:8191:8191 --memory 1g --memory-swap 1g -e LOG_LEVEL=info \
  ghcr.io/flaresolverr/flaresolverr@sha256:139dfee1c6f89249c8d665d1333a42e8ec74ec0a86bc6bb1c8461e10d3a66a47
