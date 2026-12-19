#!/bin/bash
# Double-click to start the Pose Editor. It opens in your browser and saves into this folder.
cd "$(dirname "$0")" || exit 1
exec python3 server.py
