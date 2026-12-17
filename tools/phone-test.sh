#!/usr/bin/env bash
# Load the locally served site (tools/serve.sh must be running) in an emulated Pixel 7
# and save screenshots of several views to Figuren/phone*.jpg.
cd "$(dirname "$0")/../Figuren" && node phonetest.cjs
