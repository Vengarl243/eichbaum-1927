#!/usr/bin/env bash
# Serve the web version on port 8765 (home network: http://<this PC's IP>:8765/)
cd "$(dirname "$0")/../docs" && exec python -m http.server 8765 --bind 0.0.0.0
