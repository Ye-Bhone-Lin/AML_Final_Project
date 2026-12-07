#!/bin/bash
# Start SmartTrafficRL 3D Three.js Prototype on http://localhost:8765
cd "$(dirname "$0")/web_3d" || exit 1
echo "Starting SmartTrafficRL 3D Prototype at http://localhost:8765 ..."
echo "Press Ctrl+C to stop the server."
(sleep 1 && open "http://localhost:8765") &
python3 -m http.server 8765
