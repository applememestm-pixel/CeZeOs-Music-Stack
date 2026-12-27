#!/usr/bin/env bash
set -euo pipefail
# No external pulls; use preinstalled official digest-pinned images.
root="$(cd "$(dirname "$0")/.." && pwd)"
scratch="$(mktemp -d /tmp/cezeos-music-smoke-XXXXXXXX)"
project="cezeos-music-qa-$(basename "$scratch" | tail -c9 | tr '[:upper:]' '[:lower:]')"
[[ "$project" =~ ^cezeos-music-qa-[a-z0-9]+$ ]]
envfile="$scratch/private/config.env"
cleanup() {
  local status=$?
  trap - EXIT
  if [[ -f "$envfile" ]]; then
    docker compose --project-name "$project" --env-file "$envfile" -f "$root/compose.yaml" down --volumes >/dev/null 2>&1 || {
      echo "QA cleanup incomplete. Only project: $project." >&2; exit 1;
    }
  fi
  [[ "$scratch" == /tmp/cezeos-music-smoke-* ]] && rm -rf -- "$scratch"
  exit "$status"
}
trap cleanup EXIT
read -r nav muse < <(python3 - <<'PY'
import socket
with socket.socket() as a, socket.socket() as b:
    a.bind(("127.0.0.1",0)); b.bind(("127.0.0.1",0))
    print(a.getsockname()[1], b.getsockname()[1])
PY
)
mkdir -m 700 "$scratch/music"
python3 "$root/setup.py" --state "$scratch/private" --project "$project" init --music "$scratch/music" --navidrome-port "$nav" --audiomuse-port "$muse"
dc=(docker compose --project-name "$project" --env-file "$envfile" -f "$root/compose.yaml")
"${dc[@]}" config --quiet
"${dc[@]}" up -d --pull never --wait --wait-timeout 180
"${dc[@]}" ps
curl -fsS "http://127.0.0.1:$nav/ping" >/dev/null
curl -fsS "http://127.0.0.1:$muse/api/health" >/dev/null
"${dc[@]}" exec -T audiomuse curl -fsS http://navidrome:4533/ping >/dev/null
n_id="$("${dc[@]}" ps -q navidrome)"
db_id="$("${dc[@]}" ps -q postgres)"
w_id="$("${dc[@]}" ps -q worker)"
test "$(docker inspect "$n_id" --format '{{range .Mounts}}{{if eq .Destination "/music"}}{{not .RW}}{{end}}{{end}}')" = true
test "$(docker inspect "$db_id" --format '{{json .HostConfig.PortBindings}}')" = '{}'
test "$(docker inspect "$w_id" --format '{{json .HostConfig.PortBindings}}')" = '{}'
test "$(docker network inspect "${project}_database" --format '{{.Internal}}')" = true
python3 "$root/tests/smoke_http.py" "$nav" "$muse"
"${dc[@]}" restart navidrome audiomuse
"${dc[@]}" up -d --pull never --wait --wait-timeout 180
test "$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$muse/api/cron")" = 401
python3 "$root/setup.py" --state "$scratch/private" --project "$project" portal
grep -q "127.0.0.1:$nav" "$scratch/private/portal.html"
grep -q "127.0.0.1:$muse" "$scratch/private/portal.html"
echo "PASS: clean boot, official first-run authentication, isolation and persistence."
