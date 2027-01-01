#!/bin/sh
# Runs the back end and front end together. Ctrl-C stops both.
set -eu
cd "$(dirname "$0")/.."

(cd backend && exec uv run uvicorn app.main:app --port 8010 --timeout-graceful-shutdown 5) &
backend=$!
# Not `npm run dev`: npm can exit without stopping Vite, which then keeps the port.
(cd frontend && exec node_modules/.bin/vite) &
frontend=$!

trap 'kill $backend $frontend 2>/dev/null || true' EXIT
trap 'exit 130' INT TERM
# macOS sh has no `wait -n`, so poll: stop everything once either one exits.
while kill -0 $backend 2>/dev/null && kill -0 $frontend 2>/dev/null; do
	sleep 1
done
