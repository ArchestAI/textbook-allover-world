#!/bin/zsh
# One Earth galaxy launcher — starts the local server (if needed) and opens the page.
cd "$(dirname "$0")/.."
lsof -iTCP:8765 -sTCP:LISTEN >/dev/null 2>&1 || { nohup python3 -m http.server 8765 >/dev/null 2>&1 & sleep 0.7; }
open "http://localhost:8765/galaxy/index.html"
