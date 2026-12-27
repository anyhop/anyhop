#!/usr/bin/env bash
# Execute an installed wheel or sdist in an otherwise empty environment.
set -euo pipefail

artifact=${1:?usage: release-artifact-smoke.sh DIST}
root=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
cleanup() {
	if [ -n "${pid:-}" ]; then
		kill -TERM "$pid" 2>/dev/null || true
		wait "$pid" 2>/dev/null || true
	fi
	rm -rf "$work"
}
trap cleanup EXIT

python3 -m venv "$work/venv"
uv export --project "$root" --frozen --no-dev --no-emit-project \
	--format requirements-txt --output-file "$work/requirements.txt" >/dev/null
"$work/venv/bin/pip" install --require-hashes -r "$work/requirements.txt"
"$work/venv/bin/pip" install --no-deps "$artifact"

export ANYHOP_HOME="$work/state"
# Bind a free loopback port, not a fixed one: a dev machine commonly has
# whatever fixed port the CI default names already taken by another service.
port=$(python3 -c 'import socket
s = socket.socket()
s.bind(("127.0.0.1", 0))
print(s.getsockname()[1])
s.close()')
export ANYHOP_API_LISTEN="127.0.0.1:$port"
export ANYHOP_API_PORT="$port"
export ANYHOP_API_SECRET=release-artifact-smoke-secret
"$work/venv/bin/anyhop" version
"$work/venv/bin/anyhop" --help >/dev/null
# The dist must declare exactly one console script — the supervised CLI. A
# direct daemon-function entry point would bypass the supervision wrappers.
"$work/venv/bin/python" - <<'PY'
import importlib.metadata as md
eps = [
    ep.name
    for ep in md.distribution("anyhop").entry_points
    if ep.group == "console_scripts"
]
assert eps == ["anyhop"], eps
PY

"$work/venv/bin/anyhop" run >"$work/daemon.log" 2>&1 &
pid=$!
for _ in $(seq 1 90); do
	"$work/venv/bin/anyhop" health >/dev/null 2>&1 && break
	kill -0 "$pid" 2>/dev/null || {
		cat "$work/daemon.log" >&2
		exit 1
	}
	sleep 1
done
"$work/venv/bin/anyhop" health
"$work/venv/bin/python" - <<'PY'
import json, os, urllib.error, urllib.request
base = f"http://127.0.0.1:{os.environ['ANYHOP_API_PORT']}"
auth = {"Authorization": "Bearer " + os.environ["ANYHOP_API_SECRET"]}
data = json.load(urllib.request.urlopen(urllib.request.Request(base + "/api/v1/status", headers=auth), timeout=10))
assert "channel_count" in data, data
try:
    urllib.request.urlopen(base + "/api/v1/status", timeout=10)
    raise SystemExit("unauthenticated API request succeeded")
except urllib.error.HTTPError as error:
    assert error.code in (401, 403), error.code
PY
kill -TERM "$pid"
wait "$pid"
pid=
grep -q "data plane released" "$work/daemon.log"
